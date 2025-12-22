import json
import sqlite3
import threading
import os


class DataStream:
    def __init__(self, db_path='data/news.db', json_path='data/data.json'):
        self.db_path = db_path
        self.json_path = json_path
        self.lock = threading.Lock()
        self._init_db()

    def _init_db(self):
        os.makedirs('data', exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.execute('''CREATE TABLE IF NOT EXISTS news 
                     (id TEXT PRIMARY KEY, title TEXT, link TEXT, source TEXT, date TEXT)''')
        conn.close()

    def save_batch(self, items):
        if not items: return
        with self.lock:
            # 1. 写入 SQLite (使用 INSERT OR IGNORE 防止重复)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            for item in items:
                cursor.execute("INSERT OR IGNORE INTO news VALUES (?,?,?,?,?)",
                               (item['link'], item['title'], item['link'], item['source'], item['date']))
            conn.commit()
            conn.close()

            # 2. 写入 JSON (追加或重写，此处演示全量更新)
            # 实际生产中建议只存储最新 500 条以防文件过大
            current_data = []
            if os.path.exists(self.json_path):
                with open(self.json_path, 'r', encoding='utf-8') as f:
                    current_data = json.load(f)

            # 去重合并
            links = {i['link'] for i in current_data}
            for item in items:
                if item['link'] not in links:
                    current_data.append(item)

            with open(self.json_path, 'w', encoding='utf-8') as f:
                json.dump(current_data, f, ensure_ascii=False, indent=2)