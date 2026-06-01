"""
save_server.py
──────────────
Lightweight local HTTP server that receives a note POST from the browser
and writes it directly to the Obsidian trunk folder.

Run:  python save_server.py
Then: Chrome JS → fetch('http://127.0.0.1:8766', { method:'POST', body: JSON.stringify({filename, content}) })
"""

import http.server
import json
import os
import sys
import threading
from config import TRUNK, SERVER_PORT


class NoteHandler(http.server.BaseHTTPRequestHandler):

    def do_OPTIONS(self):
        self._cors()

    def do_POST(self):
        try:
            length = int(self.headers["Content-Length"])
            data = json.loads(self.rfile.read(length).decode("utf-8"))

            action = data.get("action", "save")

            if action == "save":
                # Single-shot save
                path = os.path.join(TRUNK, data["filename"])
                os.makedirs(TRUNK, exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(data["content"])
                self._respond(200, "saved")
                print(f"SAVED: {path} ({len(data['content'])} chars)", flush=True)
                threading.Thread(target=self.server.shutdown, daemon=True).start()

            elif action == "chunk":
                # Chunked transfer — accumulate
                if not hasattr(self.server, "_chunks"):
                    self.server._chunks = {}
                self.server._chunks[data["index"]] = data["content"]
                self._respond(200, "ok")
                print(f"Chunk {data['index']} received", flush=True)

            elif action == "finalize":
                # Assemble chunks and write
                total = data["total"]
                chunks = getattr(self.server, "_chunks", {})
                if len(chunks) >= total:
                    content = "".join(chunks[i] for i in range(total))
                    path = os.path.join(TRUNK, data["filename"])
                    os.makedirs(TRUNK, exist_ok=True)
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(content)
                    self._respond(200, "saved")
                    print(f"SAVED (chunked): {path} ({len(content)} chars)", flush=True)
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                else:
                    missing = [i for i in range(total) if i not in chunks]
                    self._respond(400, f"missing chunks: {missing}")

        except Exception as e:
            self._respond(500, str(e))
            print(f"ERROR: {e}", flush=True)

    def _cors(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _respond(self, code: int, body: str):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass  # suppress default Apache-style logging


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else SERVER_PORT
    server = http.server.HTTPServer(("127.0.0.1", port), NoteHandler)
    print(f"READY on port {port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
