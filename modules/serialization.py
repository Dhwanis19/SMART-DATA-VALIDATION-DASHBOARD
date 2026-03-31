#every time someone uploads and processes a dataset, this file saves the session to datasets.json and can load it back anytime for the history panel.
import os
import json
import datetime
from utils.decorators import log_decorator, error_handler

DATA_FILE = "data/datasets.json"


class SessionSerializer:

    def __init__(self):
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w") as f:
                json.dump([], f)


    @log_decorator
    @error_handler
    def save_session(self, session_data: dict):
        sessions = self._load_all()

        # add a unique id and timestamp if not already there
        if "id" not in session_data:
            session_data["id"] = f"session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if "saved_at" not in session_data:
            session_data["saved_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        sessions.append(session_data)

        with open(DATA_FILE, "w") as f:
            json.dump(sessions, f, indent=4, default=str)

        return {
            "success"   : True,
            "message"   : "Session saved successfully",
            "session_id": session_data["id"],
            "total"     : len(sessions)
        }


    @log_decorator
    @error_handler
    def load_all_sessions(self):
        sessions = self._load_all()
        # reverse so newest shows first on dashboard
        return {
            "success" : True,
            "sessions": list(reversed(sessions)),
            "total"   : len(sessions)
        }


    @log_decorator
    @error_handler
    def load_session(self, session_id: str):
        sessions = self._load_all()
        for s in sessions:
            if s.get("id") == session_id:
                return {"success": True, "session": s}
        return {"success": False, "error": f"Session '{session_id}' not found"}


    @log_decorator
    @error_handler
    def delete_session(self, session_id: str):
        sessions  = self._load_all()
        filtered  = [s for s in sessions if s.get("id") != session_id]

        with open(DATA_FILE, "w") as f:
            json.dump(filtered, f, indent=4, default=str)

        return {
            "success": True,
            "message": f"Session '{session_id}' deleted",
            "total"  : len(filtered)
        }


    @log_decorator
    @error_handler
    def clear_all_sessions(self):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)
        return {"success": True, "message": "All sessions cleared"}


    @error_handler
    def get_storage_stats(self):
        sessions = self._load_all()
        return {
            "total_sessions"  : len(sessions),
            "total_rows"      : sum(s.get("rows", 0) for s in sessions),
            "files_processed" : len(set(s.get("filename", "") for s in sessions)),
            "last_session"    : sessions[-1].get("saved_at", "none") if sessions else "none"
        }

    def _load_all(self):
        self._ensure_file_exists()
        with open(DATA_FILE, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []