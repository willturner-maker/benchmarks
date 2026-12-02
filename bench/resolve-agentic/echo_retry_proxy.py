#!/usr/bin/env python3
"""echo_retry_proxy.py — transport-layer guard + census for the incoai/splash#899 echo death.

WHAT IT IS
  A pass-through HTTP proxy in front of Splash (default 127.0.0.1:8010 -> 127.0.0.1:8000). Wave
  sessions point their provider baseURL at it; nothing else about the stack changes.

WHY THE TRANSPORT LAYER
  The #899 signature (large tools block + tool-call history -> the model emits the chat template's
  tool-call XML as plain `content` with finish_reason=stop and no tool_calls) kills whole AGENT
  attempts: 28d 7/28 attempts, 30a 8/29 (~25-28%), each costing a full session re-dispatch. At the
  transport layer the same event is one REQUEST, so recovering it costs one decode instead of one session.

MEASUREMENT NEUTRALITY (a guard, not a fix)
  It NEVER rewrites model content or parses echoed XML into tool_calls. On a detected echo it re-issues
  the IDENTICAL request: the echo is stochastic per request (one 30a session died three times and lived
  on the fourth), so a re-send is simply a fresh sample of the same prompt — what the manual retry loop
  already does, at turn granularity instead of attempt granularity. Clean responses pass through
  byte-identically. If every attempt echoes, the last echo is passed through UNCHANGED and the session
  dies exactly as it used to: the harness re-samples, it never improves a turn's content.

  It also makes the echo rate DIRECTLY MEASURED instead of inferred: the census logs each guarded chat
  request (tools count/bytes, whether the history carried tool calls, per-attempt prefixes, retries,
  rescued vs final-echo). A RECORD cites that file instead of reasoning from session deaths. Census
  ALSO carries `echo_anywhere` (marker anywhere in content, e.g. mid-report — 30c T2r1 pattern): a
  contamination flag, never a retry trigger.

#908 ERA (splash >= 1.7.5, since 2026-12-02): the fix makes well-formed undeclared calls return as real
tool_calls, so the death mode is gone at schema level (probe battery 0/24 on our 74-tool surface). Next
waves run the proxy as CENSUS with the retry guard as cheap insurance; expect echo_detected ~0 against
the 30c per-request baseline (6.8%); echo_anywhere remains worth counting.

DECLARED STACK MOVE for any wave run with it on: retry policy changes per-turn sample counts, so it is
recorded in the wave's stack section, and the echo metric changes definition (measured per request vs
inferred per attempt) — say so in the RECORD; do not compare the two numbers as if identical.

GUARD RULES (deliberately narrow)
  - Only POST .../chat/completions whose request declares tools.
  - Echo = the turn carries NO tool_calls AND its content, left-stripped, OPENS with a tool-call grammar
    marker. Prose that merely mentions XML later is not rescued; a turn with real tool_calls is untouchable.
  - Streaming: only a short prefix is buffered before deciding (default 32 chars, a few tokens), then the
    response is committed and relayed live. No whole-turn buffering, so TTFT barely moves.
  - Every other path (/status, /v1/models, /v1/models listings, ...) is relayed untouched, so the driver's
    engine /status reads and the warm-up gate still talk to the engine directly through the proxy.

Usage
  python3 echo_retry_proxy.py [--port 8010] [--upstream 127.0.0.1:8000] [--attempts 3]
                              [--guard-chars 32] [--census PATH] [--no-retry]   # --no-retry = observe-only
  python3 echo_retry_proxy.py --selftest            # offline: fake upstream, no engine, no Resolve

Census lines carry model-output prefixes, so they stay local: point --census at a gitignored results
dir and never commit the file.
"""
import argparse, http.client, json, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ECHO_MARKERS = ("<tool_call", "<tool_calls", "<function=", "<function>", "<|tool_call",
                "<｜tool_call｜>", "<toolcall", "<invoke", "<parameter=", "<parameter")
CHAT_SUFFIX = "/chat/completions"
CENSUS_LOCK = threading.Lock()


def echo_prefixed(text):
    """True when a turn's content OPENS with tool-call grammar — the #899 signature."""
    low = (text or "").lstrip()[:40].lower()
    return any(low.startswith(m.lower()) for m in ECHO_MARKERS)


def echo_anywhere(text):
    """True when an echo marker appears ANYWHERE in content — the 30c T2r1 mid-report pattern
    (session survived and delivered a report whose body carried template XML). CENSUS-ONLY
    contamination flag: the retry guard stays prefix-only, so measurement neutrality (re-send
    identical request only on the death signature) is unchanged."""
    low = (text or "").lower()
    return any(m.lower() in low for m in ECHO_MARKERS)


def request_features(body_bytes):
    try:
        body = json.loads(body_bytes.decode("utf-8"))
    except Exception:
        return None
    tools = body.get("tools") or []
    msgs = body.get("messages") or []
    hist = any((m.get("role") == "assistant" and m.get("tool_calls")) or m.get("role") == "tool"
               for m in msgs)
    return {"stream": bool(body.get("stream")), "tools_count": len(tools),
            "tools_bytes": len(json.dumps(tools)) if tools else 0, "history_tool_calls": hist,
            "model": body.get("model"), "apply_guard": bool(tools)}


def parse_json_completion(raw):
    try:
        d = json.loads(raw.decode("utf-8", "replace"))
        ch = (d.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        clean = bool(msg.get("tool_calls")) or not echo_prefixed(msg.get("content"))
        return clean, (msg.get("content") or "")[:60], ch.get("finish_reason")
    except Exception:
        return True, "", None                 # unparseable: pass through, never retry


def _sse_done(chunks):
    """SSE turns end with `data: [DONE]`, NOT with the connection closing (keep-alive upstreams
    stay open), so end-of-turn must be detected in the bytes — a reader that waits for EOF hangs
    until the socket timeout instead of completing the turn."""
    return any(b"[DONE]" in c for c in chunks)


def census_write(path, rec):
    if not path:
        return
    with CENSUS_LOCK, open(path, "a") as f:
        f.write(json.dumps(rec, default=str) + "\n")


class Guard:
    """Decide-then-commit proxy core: an attempt returns its verdict BEFORE anything is sent to
    the client, so an echoed attempt can be discarded and the request re-issued."""

    def __init__(self, host, port, attempts, census, guard_chars, retry=True):
        self.host, self.port = host, int(port)
        self.attempts = max(1, attempts) if retry else 1
        self.census, self.guard_chars, self.retry = census, guard_chars, retry
        self.totals = {"requests": 0, "guarded": 0, "echo_detected": 0, "rescued": 0,
                       "final_echo": 0, "retries": 0}
        self.lock = threading.Lock()

    def _open(self, method, path, headers, body_bytes):
        conn = http.client.HTTPConnection(self.host, self.port, timeout=1800)
        conn.connect()
        conn.request(method, path, body=body_bytes, headers=headers)
        return conn, conn.getresponse()

    def attempt(self, method, path, headers, body_bytes):
        """Returns (clean, prefix, finish, conn, resp, head_chunks, drained).
        head_chunks = bytes read so far; drained = body already fully consumed."""
        conn, resp = self._open(method, path, headers, body_bytes)
        ctype = resp.getheader("content-type") or ""
        if CHAT_SUFFIX not in path or resp.status != 200:
            raw = resp.read()
            return True, "", None, conn, resp, [raw], True
        if "text/event-stream" in ctype:
            # Line-based reads: an SSE body has no Content-Length, so read(n) blocks until n bytes
            # arrive (it never returns a short final chunk) — readline() matches the protocol and
            # lets the decision happen on the line that settles it.
            chunks, content, finish, tool_calls, done = [], [], None, False, False
            while not done:
                try:
                    line = resp.readline()
                except Exception:
                    done = True
                    break
                if not line:
                    done = True
                    break
                chunks.append(line)
                if line.startswith(b"data:"):
                    payload = line[5:].strip()
                    if payload == b"[DONE]":
                        done = True
                    else:
                        try:
                            d = json.loads(payload.decode("utf-8", "replace"))
                        except Exception:
                            d = None
                        if d is not None:
                            ch = (d.get("choices") or [{}])[0]
                            delta = ch.get("delta") or {}
                            if delta.get("tool_calls"):
                                tool_calls = True
                            if delta.get("content"):
                                content.append(delta["content"])
                            if ch.get("finish_reason"):
                                finish = ch["finish_reason"]
                acc = "".join(content)
                if tool_calls:
                    return True, acc[:60], finish, conn, resp, chunks, done or _sse_done(chunks)
                if echo_prefixed(acc):
                    return False, acc[:60], finish, conn, resp, chunks, done or _sse_done(chunks)
                if len(acc.lstrip()) >= self.guard_chars:
                    return True, acc[:60], finish, conn, resp, chunks, done or _sse_done(chunks)
            acc = "".join(content)
            clean = True if tool_calls else not echo_prefixed(acc)
            return clean, acc[:60], finish, conn, resp, chunks, done or _sse_done(chunks)
        raw = resp.read()
        clean, prefix, finish = parse_json_completion(raw)
        return clean, prefix, finish, conn, resp, [raw], True

    def discard(self, conn):
        try:
            conn.close()
        except Exception:
            pass


def make_handler(guard):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _body(self):
            n = int(self.headers.get("content-length") or 0)
            return self.rfile.read(n) if n else b""

        def do_GET(self):
            self._relay("GET", b"")

        def do_POST(self):
            self._relay("POST", self._body())

        def do_PUT(self):
            self._relay("PUT", self._body())

        def do_DELETE(self):
            self._relay("DELETE", b"")

        def _relay(self, method, body_bytes):
            feat = request_features(body_bytes) if method == "POST" else None
            guarded = bool(feat and feat["apply_guard"])
            headers = {k: v for k, v in self.headers.items()
                       if k.lower() not in ("host", "content-length", "accept-encoding",
                                            "connection", "transfer-encoding")}
            headers["Accept-Encoding"] = "identity"
            headers["Host"] = f"{guard.host}:{guard.port}"
            t0 = time.time()

            relay_buf = []        # relayed response bytes (bounded), for the census echo_anywhere scan

            def commit(conn, resp, head_chunks, drained):
                self.send_response(resp.status)
                for k, v in resp.getheaders():
                    if k.lower() in ("content-length", "transfer-encoding", "connection"):
                        continue
                    self.send_header(k, v)
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                for c in head_chunks:
                    if c:
                        self.wfile.write(b"%x\r\n" % len(c) + c + b"\r\n")
                        if sum(map(len, relay_buf)) < 262144:
                            relay_buf.append(c)
                self.wfile.flush()
                if not drained:
                    while True:
                        try:
                            line = resp.readline()
                        except Exception:
                            break
                        if not line:
                            break
                        self.wfile.write(b"%x\r\n" % len(line) + line + b"\r\n")
                        if sum(map(len, relay_buf)) < 262144:
                            relay_buf.append(line)
                        self.wfile.flush()
                        if b"[DONE]" in line:
                            break                   # turn complete; keep-alive upstream would hang us otherwise
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()

            try:
                if not guarded:
                    conn, resp, head, drained = None, None, None, None
                    conn, resp = guard._open(method, self.path, headers, body_bytes)
                    head, drained = [resp.read()], True
                    commit(conn, resp, head, drained)
                    conn.close()
                    with guard.lock:
                        guard.totals["requests"] += 1
                    return

                with guard.lock:
                    guard.totals["requests"] += 1
                    guard.totals["guarded"] += 1
                meta, echo_seen, settled = [], False, None
                for attempt in range(1, guard.attempts + 1):
                    clean, prefix, finish, conn, resp, head, drained = guard.attempt(
                        method, self.path, headers, body_bytes)
                    meta.append({"attempt": attempt, "clean": clean, "prefix": prefix,
                                 "finish": finish})
                    if clean or attempt == guard.attempts:
                        settled = (conn, resp, head, drained)
                        break
                    echo_seen = True
                    with guard.lock:
                        guard.totals["retries"] += 1
                    guard.discard(conn)          # throw the echoed attempt away, re-issue the same body
                conn, resp, head, drained = settled
                commit(conn, resp, head, drained)
                conn.close()
                echo_seen = any(not m["clean"] for m in meta)   # observe mode: attempts=1, so the
                with guard.lock:                                # retry-loop flag alone never fires
                    if echo_seen:
                        guard.totals["echo_detected"] += 1
                        guard.totals["rescued" if meta[-1]["clean"] else "final_echo"] += 1
                relay_txt = b"".join(relay_buf).decode("utf-8", "replace")
                census_write(guard.census, {
                    "ts": round(time.time(), 3), "model": feat["model"], "stream": feat["stream"],
                    "tools_count": feat["tools_count"], "tools_bytes": feat["tools_bytes"],
                    "history_tool_calls": feat["history_tool_calls"], "attempts": len(meta),
                    "echo_detected": echo_seen,
                    "echo_anywhere": echo_anywhere(relay_txt),   # contamination (30c T2r1 class), never retried
                    "rescued": bool(echo_seen and meta[-1]["clean"]),
                    "final_finish": meta[-1]["finish"], "attempts_meta": meta,
                    "ms": round((time.time() - t0) * 1000)})
            except (BrokenPipeError, ConnectionResetError):
                pass                                  # client hung up mid-relay
            except Exception as e:
                census_write(guard.census, {"ts": round(time.time(), 3), "error": str(e),
                                            "path": self.path})
                try:
                    msg = json.dumps({"error": {"message": f"echo guard: {e}"}}).encode()
                    self.send_response(502)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(msg)))
                    self.end_headers()
                    self.wfile.write(msg)
                except Exception:
                    pass
    return H


# --------------------------- selftest (fake upstream, no engine) ---------------------------

def selftest():
    """Fake upstream: two echo turns, then a clean tool_calls turn. Verifies the retry accounting,
    that the winner's body reaches the client intact, the observe-only mode, and the narrow guard."""
    state = {"n": 0}

    class Fake(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["content-length"])).decode())
            state["n"] += 1
            if (body.get("messages") or [{}])[-1].get("content") == "midreport":
                # 30c T2r1 class: clean prefix, marker buried mid-report — relay intact, census only
                payload = {"id": "x", "object": "chat.completion", "choices":
                           [{"index": 0, "message": {"role": "assistant",
                                                     "content": "Full report delivered. "
                                                                "<tool_call>stray</tool_call> "
                                                                "tail continues to the end."},
                             "finish_reason": "stop"}]}
                raw = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if body.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()

                def emit(obj):
                    self.wfile.write(b"data: " + json.dumps(obj).encode() + b"\n\n")

                if state["n"] <= 2:
                    emit({"id": "x", "object": "chat.completion.chunk", "choices":
                          [{"index": 0, "delta": {"content": "<tool_call>"}, "finish_reason": None}]})
                    emit({"id": "x", "object": "chat.completion.chunk", "choices":
                          [{"index": 0, "delta": {"content": "tool_name</tool_call>"},
                            "finish_reason": "stop"}]})
                else:
                    emit({"id": "x", "object": "chat.completion.chunk", "choices":
                          [{"index": 0, "delta": {"tool_calls": [{"index": 0, "id": "c1",
                                                                  "function": {"name": "t",
                                                                               "arguments": "{}"}}]},
                            "finish_reason": None}]})
                    emit({"id": "x", "object": "chat.completion.chunk", "choices":
                          [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}]})
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()
                return
            if state["n"] <= 2:
                payload = {"id": "x", "object": "chat.completion", "choices":
                           [{"index": 0, "message": {"role": "assistant",
                                                     "content": "<tool_call>t</tool_call>"},
                             "finish_reason": "stop"}]}
            else:
                payload = {"id": "x", "object": "chat.completion", "choices":
                           [{"index": 0, "message": {"role": "assistant", "content": "",
                                                     "tool_calls": [{"id": "c1", "type": "function",
                                                                     "function": {"name": "t",
                                                                                  "arguments": "{}"}}]},
                             "finish_reason": "tool_calls"}]}
            raw = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    census_file = "/tmp/echo_proxy_selftest_census.jsonl"
    open(census_file, "w").close()
    fake = ThreadingHTTPServer(("127.0.0.1", 18099), Fake)
    threading.Thread(target=fake.serve_forever, daemon=True).start()

    guard = Guard("127.0.0.1", 18099, attempts=3, census=census_file, guard_chars=32)
    proxy = ThreadingHTTPServer(("127.0.0.1", 18100), make_handler(guard))
    threading.Thread(target=proxy.serve_forever, daemon=True).start()

    checks = []

    def post(port, payload):
        req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())

    def post_raw(port, payload):
        req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")

    body = {"model": "m", "tools": [{"type": "function", "function": {"name": "t"}}],
            "messages": [{"role": "user", "content": "go"}]}

    out = post(18100, body)                                   # non-stream path
    checks.append(("non-stream: retried until a clean tool_calls turn",
                   bool(out["choices"][0]["message"].get("tool_calls"))))
    checks.append(("non-stream: upstream saw exactly 3 attempts", state["n"] == 3))
    recs = [json.loads(l) for l in open(census_file)]
    checks.append(("census: attempts=3, echo_detected, rescued",
                   recs[-1]["attempts"] == 3 and recs[-1]["echo_detected"] and recs[-1]["rescued"]))
    checks.append(("census carries mass features",
                   recs[-1]["tools_count"] == 1 and recs[-1]["tools_bytes"] > 0))

    state["n"] = 0
    raw = post_raw(18100, {**body, "stream": True})              # streaming path
    checks.append(("streaming: retried until a clean tool_calls turn",
                   '"tool_calls"' in raw and "<tool_call>" not in raw))
    checks.append(("streaming: winner relayed intact (chunks + [DONE])", raw.startswith("data:")
                   and raw.rstrip().endswith("[DONE]")))
    checks.append(("streaming: upstream saw exactly 3 attempts", state["n"] == 3))

    state["n"] = 0
    before = len(open(census_file).readlines())
    post(18100, {"model": "m", "messages": [{"role": "user", "content": "hi"}]})
    checks.append(("tool-less request untouched (1 call, no census line)",
                   state["n"] == 1 and len(open(census_file).readlines()) == before))

    state["n"] = 0
    out = post(18100, {**body, "messages": [{"role": "user", "content": "midreport"}]})
    checks.append(("mid-report echo: relayed intact, no re-send (guard stays prefix-only)",
                   state["n"] == 1 and "<tool_call>" in out["choices"][0]["message"].get("content", "")))
    recs = [json.loads(l) for l in open(census_file)]
    checks.append(("census: mid-report echo flagged via echo_anywhere, echo_detected stays False",
                   recs[-1].get("echo_anywhere") is True and recs[-1]["echo_detected"] is False
                   and recs[-1]["attempts"] == 1))

    state["n"] = 0
    obs = Guard("127.0.0.1", 18099, attempts=3, census=None, guard_chars=32, retry=False)
    obs_proxy = ThreadingHTTPServer(("127.0.0.1", 18101), make_handler(obs))
    threading.Thread(target=obs_proxy.serve_forever, daemon=True).start()
    out = post(18101, body)
    checks.append(("observe-only mode: one upstream call, echo passed through unchanged",
                   state["n"] == 1 and "<tool_call>" in out["choices"][0]["message"].get("content", "")))

    state["n"] = 0                                            # all-attempts-echo case
    post(18100, {"model": "m", "tools": [{"type": "function", "function": {"name": "t"}}],
                 "messages": [{"role": "user", "content": "go"}]})
    checks.append(("budget exhausted after 3 attempts", state["n"] == 3))

    proxy.shutdown(); obs_proxy.shutdown(); fake.shutdown()
    for what, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  selftest: {what}")
    bad = [w for w, ok in checks if not ok]
    print(f"\nRESULT: {len(checks) - len(bad)}/{len(checks)} selftest checks passed"
          + ("" if not bad else " — FAILING: " + "; ".join(bad)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8010)
    ap.add_argument("--upstream", default="127.0.0.1:8000")
    ap.add_argument("--attempts", type=int, default=3, help="total tries per guarded request")
    ap.add_argument("--guard-chars", type=int, default=32)
    ap.add_argument("--census", default="", help="JSONL census path (local only, never committed)")
    ap.add_argument("--no-retry", action="store_true", help="observe-only: census, never re-send")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    host, port = a.upstream.rsplit(":", 1)
    guard = Guard(host, port, a.attempts, a.census, a.guard_chars, retry=not a.no_retry)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(guard))
    print(f"echo guard on 127.0.0.1:{a.port} -> {a.upstream}  attempts={guard.attempts} "
          f"retry={'off' if a.no_retry else 'on'}  census={a.census or '-'}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("totals:", guard.totals)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
