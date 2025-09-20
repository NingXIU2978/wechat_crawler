import re
import os
import requests
import html2text
from datetime import datetime
import hashlib
from urllib.parse import urlparse, urljoin
import time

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
        from bs4 import BeautifulSoup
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

def fetch_wechat_article_with_images(url):
    """抓取微信公众号文章并保存图片到本地"""
    # 配置请求头
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.42(0x18002a2a) NetType/WIFI Language/zh_CN",
        "Referer": "https://mp.weixin.qq.com/"
    }
    
    try:
        print("🛜 正在连接微信服务器...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        html_content = response.text
        
        # 提取文章标题
        title_match = re.search(r'<meta property="og:title" content="(.*?)"', html_content)
        title = title_match.group(1).strip() if title_match else "未命名文章"
        print(f"📌 检测到文章标题: {title}")
        
        # 创建安全文件名
        clean_title = re.sub(r'[\\/*?:"<>|]', "", title)[:50]
        base_dir = f"{clean_title}_{datetime.now().strftime('%Y%m%d')}"
        os.makedirs(base_dir, exist_ok=True)
        
        # 创建图片目录
        images_dir = os.path.join(base_dir, "images")
        
        # 处理文章中的图片
        processed_html = process_content_images(html_content, url, images_dir)
        
        # 转换HTML为Markdown
        h = html2text.HTML2Text()
        h.body_width = 0  # 禁用自动换行
        h.ignore_links = False
        markdown_content = h.handle(processed_html)
        
        # 生成Markdown文件名
        md_filename = os.path.join(base_dir, f"{clean_title}.md")
        
        # 保存Markdown文件
        with open(md_filename, "w", encoding="utf-8") as f:
            # 添加YAML front matter
            f.write("---\n")
            f.write(f"title: {title}\n")
            f.write("---\n\n")
            # f.write(f"# {title}\n\n")
            # 添加转载信息
            f.write(f"> 转载自：微信公众号 [{url}]({url})\n\n")
            f.write(markdown_content)
        
        print(f"✅ 转换成功！文章保存至: {md_filename}")
        print(f"🖼️ 图片保存至: {images_dir}")
        print(f"📝 字数统计: {len(markdown_content)} 字符")
        return True
        
    except Exception as e:
        print(f"❌ 抓取失败: {str(e)}")
        return False

if __name__ == "__main__":

    # 公众号文章链接
    WECHAT_URL = "https://mp.weixin.qq.com/s/KjFzuyjdvekNQOkQnTFz-A"
    
    print("="*50)
    print("微信公众号文章抓取工具 (本地图片版)")
    print("="*50)
    fetch_wechat_article_with_images(WECHAT_URL)
