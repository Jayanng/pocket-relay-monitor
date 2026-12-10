"""Pocket relay monitor, Vercel serverless function.

GET /api/check?height=1&relayed_hash=<hash>

Asks two independent sources for the same block and compares the hashes.
One source is the relay (the hash your gateway returned). The other is the
public Beta RPC, asked directly, with no gateway and no supplier in the
middle. If the hashes match, the relay told the truth. If they differ,
something is wrong.

No key, no account, no payment. The direct check reads public data.
Default is the recorded Dec 9, 2026 relay, block 1, session 1b138222,
pnf-pocket-beta, through the SAGE gateway in
https://github.com/Jayanng/pocket-sage-gateway-deployment
"""
import json
import urllib.request
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

RPC_URL = "https://sauron-rpc.beta.infra.pocket.network"
RECORDED_HASH = "43D60C4DC5BFEC0084F4044C506AFCD840E113851C77AE0514606231CFE3F074"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        try:
            height = int(qs.get("height", ["1"])[0])
        except ValueError:
            self._send(400, {"result": "ERROR", "error": "height must be a number"})
            return
        relayed = qs.get("relayed_hash", [RECORDED_HASH])[0]

        try:
            req = urllib.request.Request(
                f"{RPC_URL}/block?height={height}",
                headers={"User-Agent": "pocket-relay-monitor"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.load(resp)
            direct = data["result"]["block_id"]["hash"]
        except Exception as exc:
            self._send(502, {"result": "ERROR", "error": str(exc)})
            return

        result = "PASS" if direct == relayed else "FAIL"
        self._send(200, {
            "result": result,
            "height": height,
            "relayed_hash": relayed,
            "direct_hash": direct,
            "rpc": RPC_URL,
        })

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass
