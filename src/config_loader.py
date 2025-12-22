import json
import os


class ConfigLoader:
    def __init__(self, config_path='sources.json'):
        self.config_path = config_path
        self.raw_config = self._load_raw()

    def _load_raw(self):
        """基础 JSON 加载"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"配置文件未找到: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_flat_tasks(self):
        """
        核心逻辑：将层级分类的 JSON 展平为任务列表
        返回格式: [{'name': '...', 'category': '...', 'rss_type': 1, 'rss_url': '...'}, ...]
        """
        tasks = []
        categories = self.raw_config.get('categories', [])

        for cat in categories:
            cat_name = cat.get('category_name', 'Default')
            sources = cat.get('sources', [])

            for src in sources:
                # 复制 source 信息并注入 category 标签，方便后续写入数据库分类存储
                task = src.copy()
                task['category'] = cat_name
                tasks.append(task)

        return tasks

    def get_global_config(self):
        """获取爬虫全局配置（线程数、超时等）"""
        return self.raw_config.get('crawler_config', {
            "max_threads": 5,
            "timeout": 15
        })