# 微信公众号文章爬虫

## 功能介绍

[wechat_crawler.py](./wechat_crawler.py) 是一个专门用于抓取微信公众号文章的工具，它可以：

- 抓取微信公众号文章内容
- 自动下载文章中的图片并保存到本地
- 将文章内容转换为 Markdown 格式
- 保留原文链接信息
- 生成包含 YAML front matter 的 Markdown 文件

## 工作原理

1. 使用模拟手机浏览器的 User-Agent 请求微信公众号文章页面
2. 解析 HTML 内容，提取文章标题
3. 遍历文章中的所有图片链接
4. 下载图片到本地 `images` 目录
5. 使用 html2text 将 HTML 转换为 Markdown 格式
6. 生成包含元数据的 Markdown 文件

## 使用方法

1. 打开 [wechat_crawler.py](./wechat_crawler.py) 文件
2. 修改文件末尾的 `WECHAT_URL` 变量，设置为目标微信公众号文章链接：
   ```python
   WECHAT_URL = "换成文章链接"
   ```
3. 在终端中运行：
   ```bash
   python wechat_crawler.py
   ```

## 输出结果

运行完成后，将在当前目录生成以下内容：

- 一篇以文章标题命名的 Markdown 文件（如：文章标题.md）
- 一个 `images` 目录，包含文章中所有下载的图片

Markdown 文件包含：
- YAML front matter（包含文章标题）
- 原文链接信息
- 转换后的文章内容

## 注意事项

- 由于微信公众号的反爬机制，可能需要多次尝试或使用代理
- 部分文章可能有访问限制，无法抓取
- 生成的 Markdown 文件名会自动去除不合法字符
- 图片文件名使用 URL 哈希和时间戳生成，确保唯一性

## 依赖库

- requests
- beautifulsoup4
- html2text

## 自定义配置

你可以在 [wechat_crawler.py](./wechat_crawler.py) 中修改以下配置：

- User-Agent：模拟不同的浏览器访问
- 图片保存路径：修改 `images_dir` 变量
- Markdown 格式：调整 html2text 的相关参数