import os
from src.logger import get_logger

logger = get_logger(__name__)


class ProxyManager:
    _proxies = None

    @classmethod
    def get_proxies(cls):
        """
        获取全局代理配置。
        支持从环境变量或硬编码配置中读取。
        """
        if cls._proxies is None:
            # 优先从环境变量读取（生产环境常用）
            http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
            https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")

            # 如果环境变量没有，则使用本地默认配置（对应你的 127.0.0.1）
            if not http_proxy:
                # 修改为你实际的代理端口
                proxy_url = "http://127.0.0.1:7890"
                cls._proxies = {
                    "http": proxy_url,
                    "https": proxy_url,
                }
                logger.info(f"使用本地默认代理: {proxy_url}")
            else:
                cls._proxies = {
                    "http": http_proxy,
                    "https": https_proxy,
                }
                logger.info(f"检测到系统环境变量代理: {http_proxy}")

        return cls._proxies

    @classmethod
    def apply_to_requests(cls):
        """
        (高级) 强制让全局 requests 默认使用代理
        """
        proxies = cls.get_proxies()
        os.environ['HTTP_PROXY'] = proxies['http']
        os.environ['HTTPS_PROXY'] = proxies['https']