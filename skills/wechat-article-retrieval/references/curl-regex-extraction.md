# curl + Python 正则提取微信文章

本参考记录了一次成功提取的过程——文章 ID `-g-JDq6PmcrcUTpGU-U1LA`，公众号"逛逛GitHub"。

## 关键参数

| 参数 | 值 |
|---|---|
| User-Agent | `Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 ... MicroMessenger/8.0.47` |
| 连接超时 | `--connect-timeout 10` |
| 总超时 | `--max-time 25` |

## Python 提取模式

### 方案 A：单行提取 `js_content`

```python
m = re.search(r'id="js_content"[^>]*>(.*?)</div>\s*<script', content, re.DOTALL)
```

匹配微信文章正文 `div` 到最近的下一个 `<script`。这是首选方案。

### 方案 B：提取元信息

```python
# msg_title 可能以不同格式出现
re.search(r'msg_title[^>]*content="([^"]+)"', content)
# 或
re.search(r'var msg_title\s*=\s*[\'"]([^\'"]+)', content)

# 公众号信息在 data-nickname 属性
re.search(r'data-nickname="([^"]+)"', content)
# data-alias 是公众号的英文 ID
re.search(r'data-alias="([^"]+)"', content)
```

## 验证提取完整性

提取后检查输出中是否包含关键段落。例如本文的起点标志词是"最近刷 X 的时候"。

如果输出在关键位置截断，说明正则匹配范围不够——调大 `.search()` 的贪婪范围或移除 `</div>` 的匹配限制改为更宽泛的尾部模式。
