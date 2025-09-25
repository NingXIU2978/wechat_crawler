# 通用文章爬虫

## 功能介绍

[article_crawler.py](./article_crawler.py) 是一个通用的文章抓取工具，特别针对 Hexo 博客系统进行了优化，它可以：

- 抓取各种博客平台的文章内容
- 自动下载文章中的图片并保存到本地
- 将文章内容转换为 Markdown 格式
- 保留原文链接信息
- 生成符合 Hexo 格式的 Markdown 文件（包含 YAML front matter）

## 工作原理

1. 使用模拟浏览器的 User-Agent 请求目标文章页面
2. 使用 BeautifulSoup 解析 HTML 内容
3. 尝试从多个常见位置提取文章标题和正文内容
4. 遍历文章中的所有图片链接
5. 下载图片到本地 `images` 目录
6. 使用 html2text 将 HTML 转换为 Markdown 格式
7. 生成包含 Hexo 格式 YAML front matter 的 Markdown 文件

## 使用方法

1. 打开 [article_crawler.py](./article_crawler.py) 文件
2. 修改文件末尾的 `ARTICLE_URL` 变量，设置为目标文章链接：
   ```python
   ARTICLE_URL = "换成文章链接"
   ```
3. （可选）自定义标签和分类：
   ```python
   tags = ["标签1", "标签2"]
   categories = ["分类1"]
   ```
4. 在终端中运行：
   ```bash
   python article_crawler.py
   ```

## 输出结果

运行完成后，将创建一个以 `文章标题_日期` 命名的目录，其中包含：

- 一篇以文章标题命名的 Markdown 文件（如：文章标题.md）
- 一个 `images` 子目录，包含文章中所有下载的图片

Markdown 文件包含：
- Hexo 格式的 YAML front matter（包含标题、标签、分类、日期等）
- 原文链接信息
- 转换后的文章内容

## 支持的博客平台

该工具特别优化了对以下平台的支持：

- Hexo 博客系统
- 大部分通用博客平台

通过尝试多种常见的内容选择器，能够适配大多数博客系统的内容结构。

## 注意事项

- 对于有复杂反爬机制的网站可能无法正常抓取
- 部分网站可能需要登录或有访问限制
- 生成的目录和文件名会自动去除不合法字符
- 图片文件名使用 URL 哈希和时间戳生成，确保唯一性

## 依赖库

- requests
- beautifulsoup4
- html2text

## 自定义配置

你可以在 [article_crawler.py](./article_crawler.py) 中修改以下配置：

- User-Agent：模拟不同的浏览器访问
- 内容选择器：修改 `extract_article_content` 和 `fetch_hexo_article` 函数中的选择器优先级
- 图片保存路径：修改 `images_dir` 变量
- Markdown 格式：调整 html2text 的相关参数
- YAML front matter：修改生成的元数据字段