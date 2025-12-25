import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import feedparser
import urllib3
from src.logger import get_logger

# 基础配置
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logger = get_logger("TestAutocar")


def test_autocar_rss():
    url = "https://www.autocar.co.uk/rss"

    # 模拟更完整的浏览器头
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/rss+xml, application/xml;q=0.9, */*;q=0.8',
    }

    # --- 策略 1: 配置自动重试机制 ---
    session = requests.Session()
    retries = Retry(total=3,  # 总重试次数
                    backoff_factor=1,  # 重试间隔：1s, 2s, 4s...
                    status_forcelist=[500, 502, 503, 504])
    session.mount('https://', HTTPAdapter(max_retries=retries))

    # --- 策略 2: 如果你在国内，请务必检查此代理配置 ---
    # 如果你的本地代理端口不是 7890，请修改
    proxies = {
        "http": "http://127.0.0.1:7890",
        "https": "http://127.0.0.1:7890"
    }

    logger.info(f"--- 开始测试 Autocar RSS (增加重试与长超时) ---")

    try:
        # 策略 3: 将 timeout 增加到 30 秒
        response = session.get(
            url,
            headers=headers,
            proxies=proxies,  # 如果不使用代理，请设为 None
            timeout=(10, 30),  # (连接超时, 读取内容超时)
            verify=False
        )

        logger.info(f"HTTP 状态码: {response.status_code}")

        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            print(f"\n成功抓取！条目总数: {len(feed.entries)}")
            for i, entry in enumerate(feed.entries[:3], 1):
                print(f"{i}. {entry.get('title')}")
        else:
            logger.error(f"访问失败，状态码: {response.status_code}")

    except requests.exceptions.Timeout:
        logger.error("错误: 请求超时！目标服务器在 30s 内未响应。请检查梯子是否开启或尝试更换代理节点。")
    except Exception as e:
        logger.error(f"测试崩溃: {e}")


if __name__ == "__main__":
    test_autocar_rss()