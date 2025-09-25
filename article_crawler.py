import re
import os
import requests
import html2text
from datetime import datetime
import hashlib
from urllib.parse import urlparse, urljoin
import time
from bs4 import BeautifulSoup

def download_image(img_url, save_dir, referer=None):
    """下载单张图片到指定目录，返回本地路径"""
    headers = {"Referer": referer} if referer else {}
    headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    
    try:
        response = requests.get(img_url, headers=headers, timeout=10, stream=True)
        response.raise_for_status()
        
        # 生成唯一文件名 (URL哈希 + 时间戳)
        ext = os.path.splitext(urlparse(img_url).path)[1] or ".jpg"
        file_hash = hashlib.md5(img_url.encode()).hexdigest()[:8]
        timestamp = int(time.time() * 1000)
        filename = f"{file_hash}_{timestamp}{ext}"
        save_path = os.path.join(save_dir, filename)
        
        # 保存图片
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)
                
        return save_path
    except Exception as e:
        print(f"⚠️ 图片下载失败: {img_url} - {str(e)}")
        return None

def process_content_images(html_content, base_url, images_dir):
    """处理文章中所有图片：下载并替换为本地路径"""
    # 创建图片目录
    os.makedirs(images_dir, exist_ok=True)
    
    # 使用BeautifulSoup处理图片
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 处理图片标签
        for img in soup.find_all('img'):
            img_url = img.get('data-src') or img.get('src')
            if not img_url:
                continue
                
            # 转换为完整URL
            if not img_url.startswith('http'):
                img_url = urljoin(base_url, img_url)
                
            # 下载图片并替换src
            local_path = download_image(img_url, images_dir, referer=base_url)
            if local_path:
                img['src'] = os.path.join("images", os.path.basename(local_path))
        
        return str(soup)
    except ImportError:
        print("⚠️ 缺少BeautifulSoup库，图片处理受限")
        return html_content

def extract_article_content(soup):
    """从页面中提取文章标题和内容"""
    # 提取标题
    title = ""
    title_tag = soup.find('title')
    if title_tag:
        title = title_tag.get_text().strip()
    
    # 尝试查找文章内容的主容器
    # 对于Hexo博客，通常内容在 class="post-body" 或 class="article-entry" 的元素中
    content_selectors = [
        '.post-body',
        '.article-entry',
        '.post-content',
        '.content',
        'article',
        '.container'
    ]
    
    content = None
    for selector in content_selectors:
        content = soup.select_one(selector)
        if content:
            break
    
    # 如果没找到特定容器，则使用整个body
    if not content:
        content = soup.find('body')
    
    return title, str(content) if content else str(soup)

def fetch_article_with_hexo_format(url, tags=None, categories=None):
    """抓取文章并保存为Hexo格式的Markdown文件"""
    # 配置请求头
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        print("🌐 正在连接服务器...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = response.apparent_encoding  # 正确处理编码
        html_content = response.text
        
        # 使用BeautifulSoup解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取文章标题和内容
        title, content = extract_article_content(soup)
        
        if not title:
            title = "未命名文章"
        print(f"📌 检测到文章标题: {title}")
        
        # 创建安全文件名
        clean_title = re.sub(r'[\\/*?:"<>|]', "", title)[:50]
        base_dir = f"{clean_title}_{datetime.now().strftime('%Y%m%d')}"
        os.makedirs(base_dir, exist_ok=True)
        
        # 创建图片目录
        images_dir = os.path.join(base_dir, "images")
        
        # 处理文章中的图片
        processed_html = process_content_images(content, url, images_dir)
        
        # 转换HTML为Markdown
        h = html2text.HTML2Text()
        h.body_width = 0  # 禁用自动换行
        h.ignore_links = False
        h.ignore_images = False
        markdown_content = h.handle(processed_html)
        
        # 生成Markdown文件名
        md_filename = os.path.join(base_dir, f"{clean_title}.md")
        
        # 保存Markdown文件
        with open(md_filename, "w", encoding="utf-8") as f:
            # 添加Hexo YAML front matter
            f.write("---\n")
            f.write(f"title: {title}\n")
            if tags:
                f.write(f"tags: {tags}\n")
            if categories:
                f.write(f"categories: {categories}\n")
            f.write(f"date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("---\n\n")
            
            # 添加原始链接信息
            f.write(f"> 原文链接: [{url}]({url})\n\n")
            f.write(markdown_content)
        
        print(f"✅ 转换成功！文章保存至: {md_filename}")
        if os.path.exists(images_dir) and os.listdir(images_dir):
            print(f"🖼️ 图片保存至: {images_dir}")
        print(f"📝 字数统计: {len(markdown_content)} 字符")
        return True
        
    except Exception as e:
        print(f"❌ 抓取失败: {str(e)}")
        return False

def fetch_hexo_article(url, tags=None, categories=None):
    """针对Hexo博客的专门抓取函数"""
    # 配置请求头
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        print("🌐 正在连接服务器...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        html_content = response.text
        
        # 使用BeautifulSoup解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取文章标题
        title = ""
        # Hexo博客通常在 <h1 class="post-title"> 或 <title> 中有文章标题
        title_candidates = [
            soup.find('h1', class_='post-title'),
            soup.find('title')
        ]
        
        for candidate in title_candidates:
            if candidate:
                title = candidate.get_text().strip()
                # 移除可能的网站名称（通常以 | 或 - 分隔）
                title = re.split(r'[|-]', title)[0].strip()
                break
        
        if not title:
            title = "未命名文章"
        print(f"📌 检测到文章标题: {title}")
        
        # 提取文章正文内容
        # Hexo博客的内容通常在 .post-body 或 .article-entry 元素中
        content_selectors = [
            '.post-body',
            '.article-entry',
            '.post-content',
            '.content'
        ]
        
        content_element = None
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                break
        
        # 如果没找到特定容器，则使用整个body（排除header和footer）
        if not content_element:
            content_element = soup.find('body')
        
        # 创建安全文件名
        clean_title = re.sub(r'[\\/*?:"<>|]', "", title)[:50]
        base_dir = f"{clean_title}_{datetime.now().strftime('%Y%m%d')}"
        os.makedirs(base_dir, exist_ok=True)
        
        # 创建图片目录
        images_dir = os.path.join(base_dir, "images")
        
        # 处理文章中的图片
        processed_html = process_content_images(str(content_element), url, images_dir)
        
        # 转换HTML为Markdown
        h = html2text.HTML2Text()
        h.body_width = 0  # 禁用自动换行
        h.ignore_links = False
        h.ignore_images = False
        markdown_content = h.handle(processed_html)
        
        # 生成Markdown文件名
        md_filename = os.path.join(base_dir, f"{clean_title}.md")
        
        # 保存Markdown文件
        with open(md_filename, "w", encoding="utf-8") as f:
            # 添加Hexo YAML front matter
            f.write("---\n")
            f.write(f"title: {title}\n")
            if tags:
                f.write(f"tags: {tags}\n")
            if categories:
                f.write(f"categories: {categories}\n")
            f.write(f"date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("---\n\n")
            
            # 添加原始链接信息
            f.write(f"> 原文链接: [{url}]({url})\n\n")
            f.write(markdown_content)
        
        print(f"✅ 转换成功！文章保存至: {md_filename}")
        if os.path.exists(images_dir) and os.listdir(images_dir):
            print(f"🖼️ 图片保存至: {images_dir}")
        print(f"📝 字数统计: {len(markdown_content)} 字符")
        return True
        
    except Exception as e:
        print(f"❌ 抓取失败: {str(e)}")
        return False

if __name__ == "__main__":
    # 目标文章链接
    ARTICLE_URL = "换成文章链接"
    
    print("="*50)
    print("通用文章抓取工具 (Hexo格式)")
    print("="*50)
    
    # 可以自定义标签和分类
    tags = ["前端", "面试", "Web开发"]
    categories = ["面试指南"]
    
    fetch_hexo_article(ARTICLE_URL, tags=tags, categories=categories)