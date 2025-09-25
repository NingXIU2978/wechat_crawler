# 爬虫工具集

这是一套用于从不同平台抓取文章内容并转换为 Markdown 格式的 Python 爬虫工具集合。旨在帮助内容运营者和技术人员自动化获取网络公开内容并保存为本地文档。

## 功能特点

- 自动抓取网页内容
- 将 HTML 内容转换为 Markdown 格式
- 下载并保存文章中的图片
- 保留原文链接信息
- 支持多种平台（微信公众号、CSDN、通用博客等）

## 依赖库

- requests
- beautifulsoup4
- html2text

安装依赖：
```bash
pip install requests beautifulsoup4 html2text
```

## 爬虫工具列表

1. [微信公众号文章爬虫 (wechat_crawler.py)](./wechat_crawler_README.md)
2. [CSDN博客文章爬虫 (csdn_crawler.py)](./csdn_crawler_README.md)
3. [通用文章爬虫 (article_crawler.py)](./article_crawler_README.md)

每个工具都可以独立运行，具体使用方法请参考对应的详细说明文档。