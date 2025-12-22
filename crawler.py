import json
import sqlite3
import threading
from queue import Queue
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

# 加载配置
with open('configs/settings.json') as f:
    SETTINGS = json.load(f)
with open('configs/sources.json') as f:
    SOURCES = json.load(f)


class TechCrawler:
    def __init__(self):
        self.db_conn = sqlite3.connect(SETTINGS['db_path'], check_same_thread=False)
        self.init_db()
        self.data_queue = Queue()

    def init_db(self):
        self.db_conn.execute('''CREATE TABLE IF NOT EXISTS articles 
            (title TEXT, link TEXT UNIQUE, source TEXT, category TEXT, time TIMESTAMP)''')
        self.db_conn.commit()

    def fetch_rss(self, source):
        """处理 RSS 和 RSSHub 逻辑"""
        try:
            # RSSHub 有时需要特定的 Headers 模拟
            headers = {'User-Agent': 'Mozilla/5.0'}
            resp = requests.get(source['url'], headers=headers, timeout=15)
            soup = BeautifulSoup(resp.content, 'xml')
            items = soup.find_all('item')

            results = []
            for item in items:
                results.append({
                    'title': item.title.text,
                    'link': item.link.text,
                    'source': source['name'],
                    'category': source['category'],
                    'time': datetime.now()  # 实际应解析 RSS 内的时间
                })
            return results
        except Exception as e:
            print(f"Error crawling {source['name']}: {e}")
            return []

    def worker(self, source):
        """线程工作者"""
        articles = self.fetch_rss(source)
        if articles:
            self.save_to_db(articles)

    def save_to_db(self, articles):
        """流处理 1: 写入 SQLite"""
        cursor = self.db_conn.cursor()
        for art in articles:
            cursor.execute("INSERT OR IGNORE INTO articles VALUES (?, ?, ?, ?, ?)",
                           (art['title'], art['link'], art['source'], art['category'], art['time']))
        self.db_conn.commit()

    def export_hot_json(self):
        """流处理 2: 写入 data.json (24h 内 + 限额 100)"""
        cursor = self.db_conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM articles")
        categories = [r[0] for r in cursor.fetchall()]

        final_data = []
        limit_time = datetime.now() - timedelta(hours=SETTINGS['hot_window_hours'])

        for cat in categories:
            cursor.execute('''SELECT title, link, source FROM articles 
                              WHERE category = ? AND time > ? 
                              ORDER BY time DESC LIMIT ?''',
                           (cat, limit_time, SETTINGS['hot_limit']))
            rows = cursor.fetchall()
            final_data.append({
                "category": cat,
                "articles": [{"title": r[0], "link": r[1], "source": r[2]} for r in rows]
            })

        with open(SETTINGS['json_path'], 'w', encoding='utf-8') as f:
            json.dump(final_data, f, ensure_ascii=False, indent=4)

    def run(self):
        threads = []
        for source in SOURCES:
            t = threading.Thread(target=self.worker, args=(source,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        self.export_hot_json()
        self.db_conn.close()


if __name__ == "__main__":
    crawler = TechCrawler()
    crawler.run()