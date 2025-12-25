import os
import urllib3
import logging
import warnings
from urllib3.exceptions import InsecureRequestWarning

# 1. 静态压制 SSL 警告，防止日志满天飞
urllib3.disable_warnings(InsecureRequestWarning)
warnings.simplefilter('ignore', InsecureRequestWarning)
logging.getLogger("urllib3").setLevel(logging.ERROR)
logging.getLogger("requests").setLevel(logging.ERROR)


class ProxyManager:
    @staticmethod
    def get_proxy_dict(proxy_config):
        """
        将 JSON 中的配置转化为 requests 需要的字典格式
        :param proxy_config: 从 ConfigLoader 拿到的全局代理配置 (dict)
        """
        if not proxy_config:
            return None

        # 确保格式符合 requests 要求
        return {
            "http": proxy_config.get("http"),
            "https": proxy_config.get("https")
        }

    @staticmethod
    def setup_env():
        """初始化全局环境，排除本地流量代理（可选）"""
        os.environ['NO_PROXY'] = '127.0.0.1,localhost'