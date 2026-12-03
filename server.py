"""
server.py
---------
Built-in Python HTTP Web Server & REST API Controller.
Author: Sriyansh (Enrollment No: S26CSEU2403)
Team: Smart Attendance Predictor - B.Tech CSE (1st Year)

Uses only Python's standard library (`http.server`, `json`, `csv`, `io`, `os`)
so the project runs on any computer without installing external packages.
"""

import csv
import io
import json
import mimetypes
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional
from urllib.parse import urlparse

from database import AttendanceDB
from predictor import analyze_subject, compute_overall_summary, simulate_future


STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


class AttendanceHandler(BaseHTTPRequestHandler):
    """Handles static frontend files and JSON/CSV API endpoints."""

    db: AttendanceDB  # Set on the server subclass or class attribute before serving

    def log_message(self, format: str, *args: Any) -> None:
        """Keep console output clean during live presentation."""
        return

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_error_json(self, message: str, status: int = 400) -> None:
        self._send_json({"error": message}, status=status)

    def _read_json_body(self) -> Optional[Dict[str, Any]]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
            return data if isinstance(data, dict) else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    def _build_dashboard_payload(self) -> Dict[str, Any]:
        target = self.db.get_target_percentage()
        raw_subjects = self.db.list_subjects()
        enriched = []
        for subj in raw_subjects:
            prediction = analyze_subject(subj["attended"], subj["total"], target)
            enriched.append({**subj, **prediction})
        overall = compute_overall_summary(raw_subjects, target)
        logs = self.db.get_recent_logs(limit=12)
        return {
            "target": target,
            "overall": overall,
            "subjects": enriched,
            "logs": logs,
        }

    def _serve_static(self, req_path: str) -> None:
        clean_path = "index.html" if req_path in ("", "/") else req_path.lstrip("/")
        safe_path = os.path.normpath(os.path.join(STATIC_DIR, clean_path))

        # Prevent directory traversal outside static/
        if not safe_path.startswith(STATIC_DIR) or not os.path.isfile(safe_path):
            self.send_error(404, "File Not Found")
            return

        mime_type, _ = mimetypes.guess_type(safe_path)
        with open(safe_path, "rb") as f:
            content = f.read()

        self.send_response(200)
        self.send_header("Content-Type", f"{mime_type or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _export_csv(self) -> None:
        payload = self._build_dashboard_payload()
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            [
                "Subject Code",
                "Subject Name",
                "Attended",
                "Total",
                "Percentage (%)",
                "Target (%)",
                "Status",
                "Can Safely Skip",
                "Consecutive Needed",
                "Recommendation",
            ]
        )
        for s in payload["subjects"]:
            writer.writerow(
                [
                    s["code"],
                    s["name"],
                    s["attended"],
                    s["total"],
                    s["percentage"],
                    s["target"],
                    s["status_label"],
                    s["can_skip"],
                    s["must_attend"],
                    s["recommendation"],
                ]
            )
        ov = payload["overall"]
        writer.writerow([])
        writer.writerow(
            [
                "OVERALL",
                "All Subjects Combined",
                ov["attended"],
                ov["total"],
                ov["percentage"],
                ov["target"],
                ov["status_label"],
                ov["can_skip"],
                ov["must_attend"],
                ov["recommendation"],
            ]
        )
        csv_bytes = buffer.getvalue().encode("utf-8-sig")
        self.send_response(200)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", 'attachment; filename="attendance_report.csv"')
        self.send_header("Content-Length", str(len(csv_bytes)))
        self.end_headers()
        self.wfile.write(csv_bytes)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/dashboard":
            self._send_json(self._build_dashboard_payload())
        elif path == "/api/export/csv":
            self._export_csv()
        else:
            self._serve_static(path)

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/subjects":
            data = self._read_json_body()
            if data is None:
                self._send_error_json("Invalid JSON body.")
                return
            try:
                subj = self.db.add_subject(
                    code=str(data.get("code", "")),
                    name=str(data.get("name", "")),
                    attended=int(data.get("attended", 0)),
                    total=int(data.get("total", 0)),
                )
            except (ValueError, TypeError) as exc:
                self._send_error_json(str(exc))
                return
            self._send_json({"subject": subj, "dashboard": self._build_dashboard_payload()}, status=201)
            return

        mark_match = re.fullmatch(r"/api/subjects/(\d+)/mark", path)
        if mark_match:
            subj_id = int(mark_match.group(1))
            data = self._read_json_body()
            if data is None or "present" not in data:
                self._send_error_json("Body must include boolean field 'present'.")
                return
            updated = self.db.mark_attendance(subj_id, bool(data["present"]))
            if not updated:
                self._send_error_json("Subject not found.", status=404)
                return
            self._send_json({"subject": updated, "dashboard": self._build_dashboard_payload()})
            return

        if path == "/api/simulate":
            data = self._read_json_body()
            if data is None:
                self._send_error_json("Invalid JSON body.")
                return
            target = self.db.get_target_percentage()
            add_attend = int(data.get("add_attend", 0))
            add_miss = int(data.get("add_miss", 0))
            subj_id = data.get("subject_id")

            if subj_id == "overall" or subj_id is None:
                subjects = self.db.list_subjects()
                att = sum(s["attended"] for s in subjects)
                tot = sum(s["total"] for s in subjects)
                label = "All Subjects Overall"
            else:
                subj = self.db.get_subject(int(subj_id))
                if not subj:
                    self._send_error_json("Subject not found.", status=404)
                    return
                att = subj["attended"]
                tot = subj["total"]
                label = f"{subj['code']} - {subj['name']}"

            sim = simulate_future(att, tot, add_attend, add_miss, target)
            sim["label"] = label
            self._send_json(sim)
            return

        if path == "/api/settings/target":
            data = self._read_json_body()
            if data is None or "target" not in data:
                self._send_error_json("Body must include 'target'.")
                return
            try:
                new_target = self.db.set_target_percentage(float(data["target"]))
            except (ValueError, TypeError):
                self._send_error_json("Invalid target percentage.")
                return
            self._send_json({"target": new_target, "dashboard": self._build_dashboard_payload()})
            return

        if path == "/api/undo":
            reverted = self.db.undo_last_action()
            if not reverted:
                self._send_error_json("Nothing left to undo.", status=400)
                return
            self._send_json({"reverted": reverted, "dashboard": self._build_dashboard_payload()})
            return

        if path == "/api/reset":
            self.db.reset_demo_data()
            self._send_json({"dashboard": self._build_dashboard_payload()})
            return

        self._send_error_json("Unknown API endpoint.", status=404)

    def do_PUT(self) -> None:
        path = urlparse(self.path).path
        edit_match = re.fullmatch(r"/api/subjects/(\d+)", path)
        if not edit_match:
            self._send_error_json("Unknown API endpoint.", status=404)
            return

        subj_id = int(edit_match.group(1))
        data = self._read_json_body()
        if data is None:
            self._send_error_json("Invalid JSON body.")
            return
        try:
            updated = self.db.update_subject(
                subject_id=subj_id,
                code=str(data.get("code", "")),
                name=str(data.get("name", "")),
                attended=int(data.get("attended", 0)),
                total=int(data.get("total", 0)),
            )
        except (ValueError, TypeError) as exc:
            self._send_error_json(str(exc))
            return

        if not updated:
            self._send_error_json("Subject not found.", status=404)
            return
        self._send_json({"subject": updated, "dashboard": self._build_dashboard_payload()})

    def do_DELETE(self) -> None:
        path = urlparse(self.path).path
        del_match = re.fullmatch(r"/api/subjects/(\d+)", path)
        if not del_match:
            self._send_error_json("Unknown API endpoint.", status=404)
            return

        subj_id = int(del_match.group(1))
        if not self.db.delete_subject(subj_id):
            self._send_error_json("Subject not found.", status=404)
            return
        self._send_json({"deleted": subj_id, "dashboard": self._build_dashboard_payload()})


def create_server(host: str = "127.0.0.1", port: int = 8000, db_path: Optional[str] = None) -> ThreadingHTTPServer:
    """Create and return a configured ThreadingHTTPServer instance."""
    db = AttendanceDB(db_path) if db_path else AttendanceDB()

    class BoundHandler(AttendanceHandler):
        pass

    BoundHandler.db = db
    return ThreadingHTTPServer((host, port), BoundHandler)
