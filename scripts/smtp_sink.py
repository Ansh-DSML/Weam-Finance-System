"""
FILE: scripts/smtp_sink.py
DOES: A tiny local mail catcher (the no-Docker replacement for Mailhog): accepts any SMTP message and lets you read it over HTTP.
HOLDS: SmtpSink (asyncio SMTP server + JSON HTTP viewer) and a CLI. SMTP on 1025, viewer on 8025: GET /messages, DELETE /messages, GET /health.
      Messages are kept in memory only. Never use it outside development: it accepts mail for every recipient and sends nothing.
"""
import argparse
import asyncio
import json
import sys
import threading
import time
from email import message_from_bytes, policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class SmtpSink:
    def __init__(self, host: str = "127.0.0.1", smtp_port: int = 1025, http_port: int = 8025):
        self.host, self.smtp_port, self.http_port = host, smtp_port, http_port
        self.messages: list[dict] = []
        self._loop: asyncio.AbstractEventLoop | None = None
        self._smtp_server: asyncio.AbstractServer | None = None
        self._http: ThreadingHTTPServer | None = None
        self._threads: list[threading.Thread] = []
        self._ready = threading.Event()

    # ---- SMTP ---------------------------------------------------------------------------------------------
    async def _client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        async def send(line: str) -> None:
            writer.write((line + "\r\n").encode())
            await writer.drain()

        mail_from, rcpts = "", []
        try:
            await send("220 weam-sink ESMTP ready")
            while True:
                raw = await asyncio.wait_for(reader.readline(), timeout=30)
                if not raw:
                    break
                cmd = raw.decode("utf-8", "replace").strip()
                up = cmd.upper()
                if up.startswith(("EHLO", "HELO")):
                    await send("250-weam-sink")
                    await send("250 8BITMIME")
                elif up.startswith("MAIL FROM"):
                    mail_from, rcpts = cmd[10:].strip(" <>"), []
                    await send("250 OK")
                elif up.startswith("RCPT TO"):
                    rcpts.append(cmd[8:].strip(" <>"))
                    await send("250 OK")
                elif up == "DATA":
                    await send("354 End data with <CR><LF>.<CR><LF>")
                    chunks: list[bytes] = []
                    while True:
                        line = await asyncio.wait_for(reader.readline(), timeout=30)
                        if line in (b".\r\n", b".\n", b""):
                            break
                        chunks.append(line[1:] if line.startswith(b"..") else line)
                    self._store(mail_from, rcpts, b"".join(chunks))
                    await send("250 OK queued")
                elif up in ("RSET", "NOOP"):
                    await send("250 OK")
                elif up == "QUIT":
                    await send("221 bye")
                    break
                else:
                    await send("502 command not supported")        # STARTTLS/AUTH: this is a dev sink
        except (TimeoutError, ConnectionError):
            pass
        finally:
            writer.close()

    def _store(self, mail_from: str, rcpts: list[str], data: bytes) -> None:
        msg = message_from_bytes(data, policy=policy.default)
        body = msg.get_body(preferencelist=("plain", "html"))
        self.messages.append({
            "id": len(self.messages) + 1, "received_at": time.time(), "envelope_from": mail_from, "envelope_to": rcpts,
            "from": str(msg["From"] or ""), "to": str(msg["To"] or ""), "subject": str(msg["Subject"] or ""),
            "reply_to": str(msg["Reply-To"] or ""), "headers": [k.lower() for k in msg.keys()],
            "body": body.get_content() if body else "",
        })

    # ---- HTTP viewer ----------------------------------------------------------------------------------------
    def _make_http(self) -> ThreadingHTTPServer:
        sink = self

        class Handler(BaseHTTPRequestHandler):
            def _json(self, code: int, obj) -> None:
                body = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):  # noqa: N802
                if self.path.rstrip("/") == "/health":
                    return self._json(200, {"status": "ok", "messages": len(sink.messages)})
                if self.path.rstrip("/") in ("/messages", ""):
                    return self._json(200, sink.messages)
                self._json(404, {"detail": "not found"})

            def do_DELETE(self):  # noqa: N802
                sink.messages.clear()
                self._json(200, {"cleared": True})

            def log_message(self, *args):
                pass

        return ThreadingHTTPServer((self.host, self.http_port), Handler)

    # ---- lifecycle -------------------------------------------------------------------------------------------
    def start(self) -> "SmtpSink":
        def run_smtp() -> None:
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            self._smtp_server = self._loop.run_until_complete(asyncio.start_server(self._client, self.host, self.smtp_port))
            self.smtp_port = self._smtp_server.sockets[0].getsockname()[1]      # supports port 0 (tests)
            self._ready.set()
            self._loop.run_forever()

        t = threading.Thread(target=run_smtp, daemon=True)
        t.start()
        self._ready.wait(5)
        self._http = self._make_http()
        self.http_port = self._http.server_address[1]
        h = threading.Thread(target=self._http.serve_forever, daemon=True)
        h.start()
        self._threads = [t, h]
        return self

    def stop(self) -> None:
        if self._http:
            self._http.shutdown()
            self._http.server_close()
        if self._loop and self._smtp_server:
            self._loop.call_soon_threadsafe(self._smtp_server.close)
            self._loop.call_soon_threadsafe(self._loop.stop)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--smtp-port", type=int, default=1025)
    ap.add_argument("--http-port", type=int, default=8025)
    a = ap.parse_args(argv)
    sink = SmtpSink(a.host, a.smtp_port, a.http_port).start()
    print(f"smtp sink: smtp://{a.host}:{sink.smtp_port}  viewer: http://{a.host}:{sink.http_port}/messages", flush=True)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        sink.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
