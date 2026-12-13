#!/usr/bin/env python3
"""
通用网页正文提取脚本 — 不依赖 Hermes 工具，纯 Python 实现。
用于 cron 任务、对话中抓取任意 URL 的正文内容。

支持两种模式：
1. 静态 HTML 页面 → 用 BeautifulSoup 提取正文
2. JS 渲染页面 → 提取 og:description 等 meta 信息作为摘要

用法：
    python extract_content.py <url> [--output <file>] [--summary]
    python extract_content.py <url> --summary       # 只输出摘要
    python extract_content.py <url> -o article.json  # 保存到文件

依赖：pip install beautifulsoup4 lxml html2text
"""

import argparse
import json
import os
import re
import sys
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("❌ 需要安装 beautifulsoup4: pip install beautifulsoup4 lxml")
    sys.exit(1)

try:
    import html2text
except ImportError:
    html2text = None

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
]


def fetch_url(url: str, timeout: int = 15) -> str:
    """获取 URL 内容，自动重试，轮换 User-Agent"""
    for attempt in range(3):
        try:
            ua = USER_AGENTS[attempt % len(USER_AGENTS)]
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": ua,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                    "Cookie": "tt_webid=1",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                content_type = resp.headers.get("Content-Type", "")
                charset = "utf-8"
                m = re.search(r"charset=([\w-]+)", content_type, re.IGNORECASE)
                if m:
                    charset = m.group(1)
                for enc in (charset, "utf-8", "gbk", "gb2312", "utf-16", "big5"):
                    try:
                        return raw.decode(enc, errors="ignore")
                    except (UnicodeDecodeError, LookupError):
                        continue
                return raw.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 403 and attempt < 2:
                continue
            return f"<!DOCTYPE html><title>HTTP {e.code}</title><meta name='description' content='{e.code}: {e.reason}'>"
        except urllib.error.URLError as e:
            if attempt < 2:
                continue
            return f"<!DOCTYPE html><title>网络错误</title><meta name='description' content='{e.reason}'>"
        except Exception as e:
            if attempt < 2:
                continue
            return f"<!DOCTYPE html><title>错误</title><meta name='description' content='{e}'>"
    return ""


def extract_meta(soup: BeautifulSoup, names: list) -> str:
    """从 meta 标签提取属性"""
    for name in names:
        for attr in ["name", "property"]:
            el = soup.find("meta", attrs={attr: name})
            if el and el.get("content"):
                return el["content"].strip()
    return ""


def extract_content(html: str, url: str = "") -> dict:
    """从 HTML 提取正文内容"""
    soup = BeautifulSoup(html, "lxml")

    # 1. 提取标题
    title = extract_meta(soup, ["og:title", "twitter:title"]) or ""
    if not title:
        title = soup.title.string.strip() if soup.title and soup.title.string else ""
    if not title:
        h1 = soup.find("h1")
        title = h1.get_text(strip=True) if h1 else ""
    title = re.sub(r"\s*[-–—|│]\s*[^-–—|│]+$", "", title).strip()

    # 2. 提取描述（用于 JS 页面的摘要）
    description = extract_meta(soup, ["og:description", "description", "twitter:description"])

    # 3. 提取作者
    author = extract_meta(soup, ["author", "article:author"])

    # 4. 提取发布时间
    publish_time = extract_meta(soup, ["date", "article:published_time", "pubdate"])

    # 5. 判断是否为 JS 渲染页面
    body = soup.find("body")
    body_text = body.get_text(separator="\n", strip=True) if body else ""
    body_text_len = len(body_text)

    # 移除无用元素（只对非 JS 页面做）
    for tag in soup.select(
        "script, style, nav, footer, header, aside, "
        ".sidebar, .comment, .comments, .ad, .ads, "
        ".recommend, .related, .share, .social, "
        "noscript, iframe, form, button, input"
    ):
        tag.decompose()

    # 6. 提取正文
    content = ""
    is_js_rendered = False

    if body_text_len < 200 and description and len(description) > 50:
        # JS 渲染页面：用 meta 描述作为内容
        is_js_rendered = True
        content = f"[JS 渲染页面，正文由 JavaScript 动态加载，无法直接抓取]\n\n摘要：{description}\n\n"
        content += "💡 如需完整内容，请使用浏览器打开该链接。"
    else:
        # 静态页面：正常提取
        if html2text:
            h = html2text.HTML2Text()
            h.body_width = 0
            h.ignore_links = False
            h.ignore_images = True
            h.ignore_emphasis = False
            h.skip_internal_links = True
            h.protect_links = True
            h.unicode_snob = True
            content = h.handle(str(soup))
            content = re.sub(r"\n{3,}", "\n\n", content).strip()

        if not content or len(content) < 100:
            for selector in [
                "article", '[role="main"]', ".article",
                ".post", ".content", ".main", "#content","#article",
                ".article-content", ".post-content",
            ]:
                el = soup.select_one(selector)
                if el:
                    content = el.get_text(separator="\n", strip=True)
                    break
            if not content:
                content = body_text

    lines = [l.strip() for l in content.split("\n") if l.strip()]
    content = "\n".join(lines)

    # 7. 提取链接
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        text = a.get_text(strip=True)
        if href and text and len(text) > 2:
            if href.startswith("//"):
                href = "https:" + href
            elif href.startswith("/") and url:
                href = urllib.parse.urljoin(url, href)
            if href.startswith("http"):
                links.append({"title": text, "url": href})

    return {
        "title": title or "（无标题）",
        "description": description,
        "author": author,
        "publish_time": publish_time,
        "is_js_rendered": is_js_rendered,
        "content_length": len(content),
        "content": content[:50000],
        "link_count": len(links[:50]),
        "links": links[:50],
    }


def main():
    parser = argparse.ArgumentParser(description="通用网页正文提取")
    parser.add_argument("url", help="要提取的 URL")
    parser.add_argument("--output", "-o", help="保存到文件（JSON 格式）")
    parser.add_argument("--summary", "-s", action="store_true", help="只输出摘要")
    args = parser.parse_args()

    url = args.url.strip()
    if not url.startswith("http"):
        url = "https://" + url

    print(f"🌐 正在抓取: {url}", file=sys.stderr)
    html = fetch_url(url)

    if not html:
        print(json.dumps({"error": "抓取失败", "url": url}, ensure_ascii=False))
        sys.exit(1)

    result = extract_content(html, url)
    result["url"] = url
    result["fetch_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if args.summary:
        print(f"标题: {result['title']}")
        print(f"作者: {result.get('author') or '未知'}")
        print(f"字数: {result['content_length']} 字")
        if result.get("is_js_rendered"):
            print(f"⚠️  JS 渲染页面，仅提取到摘要")
            print(f"摘要: {result.get('description', '')[:200]}")
        else:
            print(f"正文预览: {result['content'][:300]}...")
    elif args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"✅ 已保存到: {args.output}")
        print(f"标题: {result['title']}")
        print(f"字数: {result['content_length']} 字")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()