# CSDN博客文章爬虫

## 功能介绍

[csdn_crawler.py](./csdn_crawler.py) 是一个专门用于抓取 CSDN 博客文章的工具，它可以：

- 抓取 CSDN 博客文章内容
- 自动下载文章中的图片并保存到本地
- 将文章内容转换为 Markdown 格式
- 保留原文链接信息
- 按文章标题创建独立的目录结构

## 工作原理

1. 使用模拟浏览器的 User-Agent 请求 CSDN 博客文章页面
2. 使用 BeautifulSoup 解析 HTML 内容
3. 提取文章标题和正文内容
4. 遍历文章中的所有图片链接
5. 下载图片到本地 `images` 目录
6. 使用 html2text 将 HTML 转换为 Markdown 格式
7. 生成 Markdown 文件

## 使用方法

1. 打开 [csdn_crawler.py](./csdn_crawler.py) 文件
2. 修改文件末尾的 `CSDN_URL` 变量，设置为目标 CSDN 文章链接：
   ```python
   CSDN_URL = "换成文章链接"
   ```
3. 在终端中运行：
   ```bash
   python csdn_crawler.py
   ```

## 输出结果

运行完成后，将创建一个以 `csdn_文章标题_日期` 命名的目录，其中包含：

- 一篇以文章标题命名的 Markdown 文件（如：文章标题.md）
- 一个 `images` 子目录，包含文章中所有下载的图片

Markdown 文件包含：
- 文章标题（H1 标题）
- 原文链接信息
- 转换后的文章内容

## 注意事项

- CSDN 可能有反爬机制，请合理控制抓取频率
- 部分文章可能需要登录才能访问，这类文章无法抓取
- 生成的目录和文件名会自动去除不合法字符
- 图片文件名使用 URL 哈希和时间戳生成，确保唯一性

## 依赖库

- requests
- beautifulsoup4
- html2text

## 自定义配置

你可以在 [csdn_crawler.py](./csdn_crawler.py) 中修改以下配置：

- User-Agent：模拟不同的浏览器访问
- 内容选择器：修改 `extract_article_content` 函数中的选择器优先级
- 图片保存路径：修改 `images_dir` 变量
- Markdown 格式：调整 html2text 的相关参数