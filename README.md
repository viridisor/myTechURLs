# 🚀 TECHURLS Dashboard

一个基于 **Python 多线程爬虫** 与 **冷热分离存储架构** 的科技资讯聚合系统，利用 **GitHub Actions** 实现 7x24 小时全自动化运行。



## 📂 工程目录说明

| 路径 | 角色 | 技术细节 |
| :--- | :--- | :--- |
| **`.github/workflows/`** | **自动化中心** | 存放 `update.yml`，定义每 2 小时自动抓取的流水线。 |
| **`configs/`** | 配置中心 | 存放 `settings.json` (全局参数) 和 `sources.json` (抓取源)。 |
| **`data/`** | 热数据区 | 存放 `data.json`，仅保留 24h 内且单源 < 100 条的精简数据。 |
| **`tests/`** | 质量保障 | 包含针对正则提取逻辑、数据完整性的单元测试。 |
| **`index.html`** | 首页视图 | 快速加载热数据，提供 20+10 的响应式增量体验。 |
| **`search.html`** | 搜索视图 | 独立页面，通过正则解析执行对冷数据 (`news.db`) 的查询。 |
| **`crawler.py`** | 核心引擎 | 多线程运行，执行 RSS/RSSHub 抓取及双流数据分发。 |
| **`news.db`** | 历史仓库 | SQLite 数据库，持久化存储所有历史记录。 |

---

## ⚙️ 自动化与部署说明

### 1. GitHub Actions 配置 (`.github/workflows/update.yml`)
项目已配置自动化流水线，核心逻辑如下：
* **触发频率**：每 2 小时运行一次 (`cron: '0 */2 * * *'`)。
* **运行环境**：Ubuntu Latest + Python 3.9。
* **数据回传**：脚本运行完成后，会自动将更新后的 `news.db` 和 `data/data.json` 提交回仓库。

### 2. GitHub Pages 部署
1. 进入仓库 **Settings** -> **Pages**。
2. 在 **Build and deployment** 处，选择 `Deploy from a branch`。
3. 分支选择 `main`，目录选择 `/ (root)`，点击 **Save**。
4. 您的站点将发布在：`https://<您的用户名>.github.io/<仓库名>/`。

### 3. 关键权限设置 (必做)
为了让 Actions 能够更新数据库，必须开启写入权限：
* 进入 **Settings** -> **Actions** -> **General**。
* 滚动到 **Workflow permissions**，选择 **Read and write permissions** 并保存。

---

## ⚙️ 业务逻辑与数据流

### 1. 双流处理机制 (Dual-Stream Processing)
爬虫启动后，数据会同时进入两个通道：
* **持久化流**：所有抓取到的条目通过 `INSERT OR IGNORE` 写入 `news.db`。
* **热分发流**：过滤出 24h 内且每个来源前 100 条的数据，覆盖写入 `data.json`。

### 2. 冷数据搜索语法 (Regex Search)
搜索框支持正则结构化查询，语法模板：
`@分类 #时间 关键字`
* **示例**：`@AI #2025-12-22 神经网络`
* **逻辑**：解析指令后，在 `search.html` 中调取 `news.db` 的历史记录。

---

## 🛠️ 配置规范

### `configs/settings.json`
```json
{
    "hot_limit": 100,
    "hot_window_hours": 24,
    "threads": 8
}