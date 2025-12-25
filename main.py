import os
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.config_loader import ConfigLoader
from src.rss_handler import fetch_native_rss
from src.rsshub_handler import fetch_rsshub
from src.storage import DataStream


def crawl_task(source, global_proxy):
    """
    单个站点的爬取任务
    """
    name = source['name']
    url = source['rss_url']
    rtype = source['rss_type']
    category = source.get('category', 'General')

    print(f"[*] 启动抓取任务: [{category}] {name}")

    try:
        # 1. 执行抓取逻辑
        if rtype == 1:
            articles = fetch_native_rss(source, global_proxy)
        elif rtype == 2:
            articles = fetch_rsshub(name, url)
        else:
            print(f" [!] 跳过未知类型: {rtype}")
            return

        # 为文章补充分类信息
        for a in articles:
            a['category'] = category

        # 2. 写入双流存储 (SQLite & JSON)
        # 3. 获取存储单例（DataStream 内部已封装 SQLite 和 JSON 分流）
        # 注意：即便这里并行创建多个 DataStream()，返回的也是同一个实例
        db_stream = DataStream()
        # 4. 执行一键分流存储
        db_stream.save_all(articles)
        print(f" [√] 完成: {name} | 新增: {len(articles)} 条")

    except Exception as e:
        print(f" [×] 任务失败: {name} | 错误: {str(e)}")


def main():
    # 初始化
    loader = ConfigLoader('configs/sources.json')
    tasks = loader.get_flat_tasks()
    global_cfg = loader.get_global_config()
    global_proxy = loader.proxy_setting

    print(f"=== eVTOL 行业情报系统 2.0 (2025-12) ===")
    print(f"任务总数: {len(tasks)} | 最大线程: {global_cfg['max_threads']}")
    print("-" * 45)

    # 使用线程池并发执行
    with ThreadPoolExecutor(max_workers=global_cfg['max_threads']) as executor:
        # 将 storage 实例传递给每个任务
        future_to_src = {executor.submit(crawl_task, task, global_proxy): task for task in tasks}

        for future in as_completed(future_to_src):
            src = future_to_src[future]
            try:
                future.result()
            except Exception as exc:
                print(f"程序运行异常: {src['name']} 生成了错误: {exc}")


    print("-" * 45)
    time.sleep(300)
    print("所有爬取任务已结束，数据已同步至 data/news.db 和 data/data.json")


if __name__ == "__main__":
    main()