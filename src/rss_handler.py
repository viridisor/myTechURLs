import feedparser


def fetch_native_rss(name, url):
    """处理类型 1: 原生 RSS 抓取"""
    print(f"[Native] 正在抓取: {name}...")
    try:
        feed = feedparser.parse(url)
        if feed.bozo:  # 检查是否为坏掉的 feed
            print(f"  [!] {name} 格式解析警告。")

        results = []
        for entry in feed.entries[:5]:  # 获取前 5 条
            results.append({
                "source": name,
                "title": entry.get("title"),
                "link": entry.get("link"),
                "date": entry.get("published")
            })
        return results
    except Exception as e:
        print(f"  [错误] 原生解析失败 {name}: {e}")
        return []