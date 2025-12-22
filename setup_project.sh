#!/bin/bash

echo "📁 正在初始化 TECHURLS 工程目录 (含配置文件及测试模块)..."

# 1. 创建核心目录结构
mkdir -p configs
mkdir -p data
mkdir -p static/css
mkdir -p static/js
mkdir -p tests

# 2. 生成配置文件
# 存放热数据限制与搜索正则配置
cat <<EOT > configs/settings.json
{
    "hot_limit": 100,
    "hot_window_hours": 24,
    "search_regex": "@(?<category>\\\\S+)|#(?<date>\\\\d{4}-\\\\d{2}-\\\\d{2})|(?<keyword>[^@#\\\\s]+)"
}
EOT

# 存放爬虫源配置
cat <<EOT > configs/sources.json
[
    {"name": "HackerNews", "url": "https://news.ycombinator.com/", "category": "tech"},
    {"name": "TechCrunch", "url": "https://techcrunch.com/", "category": "business"}
]
EOT

# 3. 生成项目说明文档 README.md
cat <<EOT > README.md
# TECHURLS Dashboard

## 📂 工程目录说明

| 路径 | 技术说明 |
| :--- | :--- |
| **config/** | **配置中心**：存放热数据阈值、搜索正则及爬虫源地址。 |
| **data/data.json** | **热数据**：最近 24 小时内且每个来源上限 100 条的数据。 |
| **news.db** | **温/冷数据**：SQLite 数据库，存储所有历史并支持正则搜索。 |
| **search.html** | **搜索页面**：独立页面，用于展示冷数据的正则查询结果。 |

## 🚀 业务规则
1. **热数据**：每 2 小时更新，仅展示 24h 内前 100 条。
2. **冷数据**：通过首页搜索框触发，支持 \`@分类\` \`#时间\` \`关键字\` 组合查询。
EOT

# 4. 生成 .gitignore
cat <<EOT > .gitignore
__pycache__/
*.py[cod]
venv/
.DS_Store
# 配置文件建议保留在仓库，除非包含敏感 Key
EOT

# 5. 安全检查：创建占位文件
[ ! -f index.html ] && touch index.html && echo "📝 已补全 index.html 占位"
[ ! -f search.html ] && touch search.html && echo "🔍 已补全 search.html 占位"
[ ! -f crawler.py ] && touch crawler.py && echo "🐍 已补全 crawler.py 占位"

echo "✅ 工程结构初始化完成！"