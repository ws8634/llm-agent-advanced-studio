import sqlite3
import hashlib
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional


class ExecutionLogger:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = os.path.join(os.getcwd(), 'execution_logs.db')
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS execution_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_fingerprint TEXT NOT NULL,
                duration_ms INTEGER NOT NULL,
                exit_code INTEGER NOT NULL,
                result_json TEXT,
                error_message TEXT,
                created_at TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    @staticmethod
    def compute_fingerprint(input_text: str) -> str:
        hash_obj = hashlib.sha256(input_text.encode('utf-8'))
        return hash_obj.hexdigest()

    def log_execution(
        self,
        input_fingerprint: str,
        duration_ms: int,
        exit_code: int,
        result: Optional[List[Dict[str, Any]]] = None,
        error_message: Optional[str] = None
    ):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        result_json = None
        if result is not None:
            result_json = json.dumps(result, ensure_ascii=False)

        cursor.execute('''
            INSERT INTO execution_logs 
            (input_fingerprint, duration_ms, exit_code, result_json, error_message, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            input_fingerprint,
            duration_ms,
            exit_code,
            result_json,
            error_message,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()

    def get_logs(self, fingerprint: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if fingerprint:
            cursor.execute('''
                SELECT * FROM execution_logs 
                WHERE input_fingerprint = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (fingerprint, limit))
        else:
            cursor.execute('''
                SELECT * FROM execution_logs 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        logs = []
        for row in rows:
            log = dict(row)
            if log['result_json']:
                log['result'] = json.loads(log['result_json'])
            else:
                log['result'] = None
            logs.append(log)

        return logs
