import json
import os


class ConfigLoader:
    def __init__(self, config_path='sources.json'):
        self.config_path = config_path
        self.raw_config = self._load_raw()
        self.proxy_setting = self.raw_config.get('global_proxy')

    def _load_raw(self):
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Missing config: {self.config_path}")
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_flat_tasks(self):
        """
        遍历字典格式的 categories
        """
        tasks = []
        # 注意这里 categories 现在是一个 dict
        categories_dict = self.raw_config.get('categories', {})

        for category_name, sources in categories_dict.items():
            for src in sources:
                task = src.copy()
                task['category'] = category_name  # 将 key (evtol/automotive) 作为分类标签
                # 如果没写 use_proxy，默认不使用
                task['use_proxy'] = src.get('use_proxy', False)
                tasks.append(task)
        return tasks

    def get_global_config(self):
        return self.raw_config.get('crawler_config', {"max_threads": 5})