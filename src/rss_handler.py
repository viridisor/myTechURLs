import feedparser
import requests
import urllib3
import logging
from src.logger import get_logger
from src.proxy_manager import ProxyManager
from src.utils.time_utils import TimeCalculator

logger = get_logger(__name__)

def fetch_native_rss(task, global_proxy_config):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    """处理类型 1: 原生 RSS 抓取"""
    name = task['name']
    url = task['rss_url']
    proxies = None
    # 记录本次抓取的快照时间
    snapshot_time = TimeCalculator.get_now_snapshot()

    if task.get('use_proxy') is True:
        proxies = ProxyManager.get_proxy_dict(global_proxy_config)

    if proxies:
        logger.info(f"[{name}] 启用代理抓取")
    else:
        logger.debug(f"[{name}] 直连抓取")
    try:
        logger.info(f"正在抓取: {name}")
        # 步骤 B: 核心修复 - 设置 verify=False 忽略证书错误
        # 同时设置 timeout 防止线程死锁
        response = requests.get(
            url,
            headers=headers,
            timeout=30,
            proxies=proxies,
            verify=False  # 忽略 SSL 证书验证
        )

        response.raise_for_status()

        # 使用 response.content (字节流) 喂给 feedparser
        feed = feedparser.parse(response.content)

        if len(feed.entries) == 0:  # 检查是否为坏掉的 feed
            print(f"  [!] {name} 格式解析警告。")
            exc = feed.bozo_exception
            # 某些异常只是警告（如编码不严谨），不影响抓取
            if len(feed.entries) > 0:
                logger.warning(f"[{name}] RSS 格式不规范，但已尝试恢复抓取。异常原因: {exc}")
            else:
                logger.error(f"[{name}] RSS 解析失败 (Bozo Error)。原因: {exc}")
                # 记录部分原文内容，方便排查是否被防火墙拦截返回了 HTML
                logger.debug(f"[{name}] 错误内容片段: {response.text[:200]}")
                return []

        results = []
        for entry in feed.entries[:5]:  # 获取前 5 条
            raw_date = entry.get("published", "")
            hours_ago = TimeCalculator.calculate_hours_ago(raw_date)
            results.append({
                "source": name,
                "title": entry.get("title"),
                "link": entry.get("link"),
                "date": hours_ago
                })
            logger.debug(f"[{name}] feed back infomation : {results}")
        return results
    except Exception as e:
        print(f"  [错误] 原生解析失败 {name}: {e}")
        return []