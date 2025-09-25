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
    """从CSDN页面中提取文章标题和内容"""
    # 提取标题 - CSDN标题通常在h1标签或title中
    title = ""
    title_tag = soup.find('h1', class_='title-article') or soup.find('title')
    if title_tag:
        title = title_tag.get_text().strip()
    
    # CSDN文章内容通常在article_content或blog-content-box类中
    content_selectors = [
        '#article_content',
        '.blog-content-box',
        '.article_content',
        'article',
        '.main-content'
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

def fetch_csdn_article(url):
    """抓取CSDN文章并保存为Markdown文件"""
    # 配置请求头 - 模拟浏览器访问
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Referer": "https://blog.csdn.net/"
    }
    
    try:
        print("🌐 正在连接CSDN服务器...")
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
        base_dir = f"csdn_{clean_title}_{datetime.now().strftime('%Y%m%d')}"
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
            # 添加文章标题
            f.write(f"# {title}\n\n")
            # 添加原文链接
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
    # 目标CSDN文章链接
    CSDN_URL = "换成文章链接"
    
    print("="*50)
    print("CSDN文章抓取工具")
    print("="*50)
    
    fetch_csdn_article(CSDN_URL)
