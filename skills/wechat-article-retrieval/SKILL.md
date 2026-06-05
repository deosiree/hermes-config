---
title: 微信公众号文章内容提取
name: wechat-article-retrieval
description: 当需要阅读/分析微信公众号文章，但 browser/web_extract 被验证码/环境异常墙挡住时，使用本 skill 绕过 anti-scraping 并提取纯文本内容。
category: research
---

# 微信公众号文章内容提取

## 触发条件

当用户分享的 `mp.weixin.qq.com/s/` 链接在 browser 或 web_extract 中返回"环境异常"验证码时，使用本 workflow。

## 原理

微信的 WAP 版文章页在请求时检查 User-Agent。用模拟手机微信浏览器的 UA 可以拿到包含文章内容的完整 HTML，然后在服务器端用正则从 `id="js_content"` 中提取富文本并转为纯文本。

## 步骤

### 1. 用 curl 带 MicroMessenger UA 请求

```bash
curl -sL -A "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 MicroMessenger/8.0.47" \
  --connect-timeout 10 --max-time 25 \
  "https://mp.weixin.qq.com/s/{ARTICLE_HASH}" 2>&1
```

> `{ARTICLE_HASH}` 即 URL 中 `s/` 后面的部分，如 `-g-JDq6PmcrcUTpGU-U1LA`

### 2. 用 Python 从 HTML 中提取正文

```python
import sys, re, html
content = sys.stdin.read()

# 提取 js_content div（首选，含富文本结构）
m = re.search(r'id="js_content"[^>]*>(.*?)</div>\s*<script', content, re.DOTALL)
if m:
    raw = m.group(1)
    text = re.sub(r'<[^>]+>', ' ', raw)          # 去 HTML 标签
    text = re.sub(r'\s+', ' ', text)              # 合并空白
    text = html.unescape(text)                    # 解码 HTML 实体
    print(text.strip())
```

### 3. 同时提取标题和元信息

```python
# 文章标题
m = re.search(r'msg_title[^>]*content="([^"]+)"', content)
# 或
m = re.search(r'<title>([^<]+)</title>', content)

# 公众号名称
m = re.search(r'data-nickname="([^"]+)"', content)

# 文章描述
m = re.search(r'description".*?content="([^"]+)"', content)
```

### 4. 备选方案

如果 curl 也返回"环境异常"：
- 让用户在微信中打开，用 **Obsidian Web Clipper** 等工具剪藏后分享
- 尝试通过 r.jina.ai 等 AI-reader 服务转发（需 web extract 后端支持）
- 让用户直接复制文章内容或截图

## 完整提取命令

```bash
curl -sL -A "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 MicroMessenger/8.0.47" \
  --connect-timeout 10 --max-time 25 \
  "https://mp.weixin.qq.com/s/{HASH}" 2>&1 | python3 -c "
import sys, re, html
content = sys.stdin.read()
t = re.search(r'msg_title[^>]*content=\"([^\"]+)', content)
if t: print('标题:', t.group(1))
n = re.search(r'data-nickname=\"([^\"]+)\"', content)
if n: print('来源:', n.group(1))
m = re.search(r'id=\"js_content\"[^>]*>(.*?)</div>\s*<script', content, re.DOTALL)
if m:
    text = re.sub(r'<[^>]+>', ' ', m.group(1))
    text = re.sub(r'\s+', ' ', text)
    text = html.unescape(text)
    print('\n正文:\n', text.strip())
"
```

## 已知限制

- 部分企业微信文章或需关注才能阅读的页面无法绕过
- 长文章的 HTML 可能被截断，需调整提取范围
- 若公众号设置"禁止非微信客户端访问"，curl 也无法绕过
- 提取结果为纯文本，丢失图片/表格/代码块样式（内容仍在）
