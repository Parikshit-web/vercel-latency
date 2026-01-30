import json
from http.server import BaseHTTPRequestHandler
import numpy as np

with open("q-vercel-latency.json") as f:
    DATA = json.load(f)

class handler(BaseHTTPRequestHandler):

    def _set_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self._set_headers()
        self.end_headers()

    def do_POST(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self._set_headers()
        self.end_headers()

        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))

        regions = body["regions"]
        threshold = body["threshold_ms"]

        result = {}

        for r in regions:
            records = [x for x in DATA if x["region"] == r]

            latencies = [x["latency_ms"] for x in records]
            uptimes = [x["uptime_pct"] for x in records]

            result[r] = {
                "avg_latency": sum(latencies) / len(latencies),
                "p95_latency": float(np.percentile(latencies, 95)),
                "avg_uptime": sum(uptimes) / len(uptimes),
                "breaches": sum(1 for x in latencies if x > threshold)
            }

        self.wfile.write(json.dumps(result).encode())
