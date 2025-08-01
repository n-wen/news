# 新闻生成站

一个自动从 Hacker News 获取新闻、生成摘要并进行分析的项目。

## 功能特点
- 自动获取 Hacker News 最新新闻列表
- 下载新闻文章内容并保存
- 生成新闻摘要和分析报告
- 提供网页界面查看新闻内容
- 支持发布到 surge 进行在线访问

## 项目结构
```
├── .gitignore           # 忽略文件配置
├── .trae/rules/         # 项目规则文件
├── analyze_news.py      # 新闻分析脚本
├── download_nltk_resources.py  # NLTK资源下载脚本
├── generate_news_summaries.py  # 新闻摘要生成脚本
├── get_news_list.py     # 获取新闻列表脚本
├── index.html           # 网页界面
└── readme.md            # 项目说明文档
```

## 依赖安装
1. 确保已安装 Python 3.7+
2. 安装所需依赖：
```bash
pip install requests beautifulsoup4 nltk matplotlib wordcloud
```
3. 下载 NLTK 资源：
```bash
python download_nltk_resources.py
```

## 使用方法
### 生成当日新闻和摘要
```bash
# 获取新闻列表
get_news_list.py

# 生成新闻摘要
generate_news_summaries.py

# 分析新闻（可选）
analyze_news.py
```

### 发布到 surge
```bash
surge --project . --domain news-box.surge.sh
```

> 注意：规则文件中 `--domian` 存在拼写错误，请确保使用上面的正确命令。

## 配置说明
- 如需修改发布的域名，请编辑 `.trae/rules/project_rules.md` 文件
- 新闻将保存在 `hackernews/` 目录下，按日期组织

## 注意事项
- 首次运行需要下载 NLTK 资源
- 确保网络连接正常，以便获取新闻内容
- 生成摘要和分析可能需要一些时间，取决于新闻数量