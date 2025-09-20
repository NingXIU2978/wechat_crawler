# wechat_crawler

微信公众号文章爬虫工具，可将微信公众号文章转换为 Markdown 格式并保存到本地，同时下载文章中的图片。

## 功能特点

- 抓取微信公众号文章内容
- 将文章转换为 Markdown 格式
- 自动下载文章中的图片并保存到本地
- 保留文章的原始格式和图片引用
- 自动生成包含文章标题和原始链接的 Markdown 文件

## 环境要求

- Python 3.6+
- requests
- beautifulsoup4
- html2text

## 安装依赖

```bash
pip install requests beautifulsoup4 html2text
```

## 使用方法

1. 修改 `wechat_crawler.py` 文件中的 `WECHAT_URL` 变量为你要抓取的微信公众号文章链接：

```python
# 公众号文章链接
WECHAT_URL = "你的文章链接"
```

2. 运行脚本：

```bash
python wechat_crawler.py
```


3. 脚本会在当前目录下生成：
   - Markdown 格式的文章文件（以文章标题命名）
   - images 文件夹，包含文章中所有下载的图片

## 输出结构

```
当前目录/
├── 文章标题.md              # 转换后的Markdown文件
├── images/                  # 图片文件夹
│   ├── 图片1.jpg
│   ├── 图片2.png
│   └── ...
└── wechat_crawler.py        # 爬虫脚本
```

## 注意事项

- 请遵守相关法律法规，仅用于学习和研究目的
- 请尊重原创内容，合理使用抓取的文章
- 过度频繁的请求可能导致 IP 被封禁，请适当控制请求频率