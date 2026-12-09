from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import socket
import struct
import subprocess
import threading
import unittest


PROBE = Path(__file__).with_name("wait-for-http.sh")


class ProbeServer(HTTPServer):
    def shutdown_request(self, request):
        # A graceful shutdown before close would hide the simulated TCP reset.
        request.close()


class ReadinessTests(unittest.TestCase):
    def run_probe(self, *, reset_first, status):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                if reset_first and len(requests) == 1:
                    linger = struct.pack("HH" if os.name == "nt" else "ii", 1, 0)
                    self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, linger)
                    return
                self.send_response(status)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, format, *args):
                pass

        with ProbeServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                result = subprocess.run(
                    ["bash", str(PROBE), f"http://127.0.0.1:{server.server_port}/healthz"],
                    capture_output=True,
                    text=True,
                    timeout=20,
                    env={**os.environ, "no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"},
                )
            finally:
                server.shutdown()
                thread.join()
        return result, requests

    def test_reset_followed_by_healthy_response(self):
        result, requests = self.run_probe(reset_first=True, status=200)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(requests, ["/healthz", "/healthz"])

    def test_persistent_unavailable_response_fails(self):
        result, requests = self.run_probe(reset_first=False, status=503)
        self.assertEqual(result.returncode, 22, result.stderr)
        self.assertGreater(len(requests), 1)
        self.assertLessEqual(len(requests), 9)


if __name__ == "__main__":
    unittest.main()
