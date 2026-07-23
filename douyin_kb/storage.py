import sqlite3, json
from pathlib import Path

class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True); self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS videos(id TEXT PRIMARY KEY,status TEXT,data TEXT,note_path TEXT,error TEXT,updated_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.db.commit()
    def done(self, aid):
        row=self.db.execute("SELECT status FROM videos WHERE id=?",(aid,)).fetchone(); return bool(row and row[0]=="done")
    def save(self, aid, status, data, note_path="", error=""):
        self.db.execute("INSERT INTO videos(id,status,data,note_path,error,updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(id) DO UPDATE SET status=excluded.status,data=excluded.data,note_path=excluded.note_path,error=excluded.error,updated_at=CURRENT_TIMESTAMP",(aid,status,json.dumps(data,ensure_ascii=False),note_path,error)); self.db.commit()
    def rows(self): return self.db.execute("SELECT data,note_path FROM videos WHERE status='done' ORDER BY updated_at DESC").fetchall()

