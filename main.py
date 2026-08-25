import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


# Replace these demo answers with verified school information.
FAQ = [
    ({"library"}, "The library is open from 8:00 AM to 10:00 PM on weekdays.", "The Library Information Page", False),
    ({"exam", "examination", "timetable"}, "Check your examination timetable in Student Portal > Academic Services.", "The Academic Services Guide", False),
    ({"course", "module", "register"}, "Open Student Portal > Academic Services > Course Registration.", "The Academic Services Guide", False),
    ({"student card", "student id"}, "Submit a student card request through Student Services.", "The Student Services Guide", False),
    ({"event", "activity", "club"}, "Check the Student Activities page for current events and registration details.", "The Student Activities Guide", False),
    ({"fee", "tuition", "payment"}, "This issue requires review by Student Services staff.", "The Student Services Handover Policy", True),
]


def answer_question(question):
    question = question.lower().strip()
    if not question:
        return {"answer": "Please enter a question.", "handoff": False, "source": "Student Services"}

    for keywords, answer_en, answer_zh, handoff in FAQ:
        if any(keyword in question for keyword in keywords):
            return {"answer": answer_en, "handoff": handoff, "source": answer_zh}

    answer = "I could not find a reliable answer. Please contact Student Services."
    return {"answer": answer, "handoff": True, "source": "Student Services"}


class ChatbotHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ["/", "/index.html"]:
            self.send_error(404)
            return

        html = (Path(__file__).parent / "index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(html))
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return

        size = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(size).decode("utf-8"))
        result = answer_question(data.get("message", ""))
        body = json.dumps(result, ensure_ascii=False).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)


print("CampusMate is running at http://127.0.0.1:8000")
server = ThreadingHTTPServer(("127.0.0.1", 8000), ChatbotHandler)

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("Server stopped.")
    server.server_close()
