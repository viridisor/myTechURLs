import feedparser
import requests


def fetch_rsshub(name, url, rsshub_instance="https://rsshub.app"):
    """处理类型 2: RSSHub 抓取"""
    # 如果 rss_url 只有路径，则拼接实例地址
    full_url = url if url.startswith("http") else f"{rsshub_instance}{url}"

    print(f"[RSSHub] 正在通过代理抓取: {name}...")

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        # 有些 RSSHub 需要通过 requests 获取内容后再解析，以防止 SSL 问题
        response = requests.get(full_url, headers=headers, timeout=15)
        feed = feedparser.parse(response.content)

        results = []
        for entry in feed.entries[:5]:
            results.append({
                "source": name,
                "title": entry.get("title"),
                "link": entry.get("link"),
                "date": entry.get("published") or entry.get("updated")
            })
        return results
    except Exception as e:
        print(f"  [错误] RSSHub 抓取失败 {name}: {e}")
        return []