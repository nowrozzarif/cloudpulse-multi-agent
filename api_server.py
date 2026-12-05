import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cloudpulse_workflow import researcher_step, strategist_step, critic_step
from cloudpulse_tools import fetch_competitor_pricing, get_internal_pricing, save_report


class CloudPulseHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"status": "online", "service": "CloudPulse Multi-Agent Workflow"})
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/run-brief":
            self._send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            data = json.loads(raw_body) if raw_body.strip() else {}
            source = data.get("competitor_source", "data/competitor_sample.html")

            comp = fetch_competitor_pricing(source)
            internal = get_internal_pricing()
            facts = researcher_step(comp, internal)
            brief = strategist_step(facts)
            score, feedback = critic_step(brief)
            revisions = 0

            if score < 8:
                revisions = 1
                brief = strategist_step(facts, feedback=feedback)
                score, feedback = critic_step(brief)

            saved_path = save_report(brief, label="TaskFlow_Pro")
            self._send_json(
                200,
                {
                    "status": "success",
                    "quality_score": score,
                    "critic_note": feedback,
                    "revisions": revisions,
                    "saved_path": saved_path,
                    "report_preview": brief[:400] + "...",
                },
            )
        except Exception as e:
            self._send_json(500, {"detail": str(e)})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), CloudPulseHandler)
    print("CloudPulse API running on http://127.0.0.1:8000 (GET /health, POST /run-brief)")
    server.serve_forever()