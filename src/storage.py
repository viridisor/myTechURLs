import sqlite3
import json
import threading
import os
from datetime import datetime
from src.logger import get_logger

logger = get_logger("Storage")


# --- 存储组件：SQLite ---
class SQLiteStorage:
    def __init__(self, db_path):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_db()

    def _init_db(self):
        create_sql = """
        CREATE TABLE IF NOT EXISTS news_articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            link TEXT UNIQUE,
            pub_date TEXT,
            source TEXT,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(create_sql)

    def save(self, articles):
        with self.lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    sql = "INSERT OR IGNORE INTO news_articles (title, link, pub_date, source, category) VALUES (?, ?, ?, ?, ?)"
                    data = [(a['title'], a['link'], a['pub_date'], a['source'], a.get('category', 'default')) for a in
                            articles]
                    cursor.executemany(sql, data)
                    conn.commit()
                    logger.debug(f"SQLite 写入完成，新增 {conn.total_changes} 条。")
            except Exception as e:
                logger.error(f"SQLite 存储异常: {e}")


# --- 存储组件：JSON ---
class JSONStorage:
    def __init__(self, json_path="data/data.json"):
        self.json_path = json_path
        self.lock = threading.Lock()

        # 确保 data 文件夹存在
        directory = os.path.dirname(os.path.abspath(self.json_path))
        if not os.path.exists(directory):
            os.makedirs(directory)
            logger.info(f"创建目录: {directory}")

    def save(self, articles):
        with self.lock:
            try:
                # 1. 读取现有 data.json
                if os.path.exists(self.json_path):
                    with open(self.json_path, 'r', encoding='utf-8') as f:
                        try:
                            root_data = json.load(f)
                        except json.JSONDecodeError:
                            root_data = {"last_updated": "", "news": []}
                else:
                    root_data = {"last_updated": "", "news": []}

                # 2. 建立现有链接集合用于快速去重
                existing_links = {item['link'] for item in root_data.get("news", [])}

                # 3. 转换并合并新数据
                new_entries = []
                for a in articles:
                    if a['link'] not in existing_links:
                        # 确保字段映射与原 data.json 格式完全一致
                        entry = {
                            "title": a['title'],
                            "link": a['link'],
                            "time": a['date'],  # 如果原格式叫 date，这里就映射过去
                            #"source": a['source'],
                            #"category": a.get('category', 'default')
                        }
                        new_entries.append(entry)

                if new_entries:
                    # 将新内容追加到列表前端（保证最新消息在最上面）
                    #root_data["news"] = new_entries + root_data["news"]
                    # 更新最后抓取时间
                    #root_data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    # 4. 写回文件
                    with open(self.json_path, 'w', encoding='utf-8') as f:
                        json.dump(root_data, f, ensure_ascii=False, indent=4)
                    logger.info(f"data/data.json 更新完成，新增 {len(new_entries)} 条")

            except Exception as e:
                logger.error(f"JSON 写入错误: {e}")

# --- 分流中心：单例模式 ---
class DataStream:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(DataStream, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized: return

        # 初始化两个具体的子存储类
        self.sqlite_engine = SQLiteStorage("data/news.db")
        self.json_engine = JSONStorage("data/data.json")

        self._initialized = True

    def save_all(self, articles):
        """分流写入：同时存入数据库和 JSON 文件"""
        if not articles:
            return

        # 这里可以使用多线程进一步优化，或者按序执行
        #self.sqlite_engine.save(articles)
        self.json_engine.save(articles)