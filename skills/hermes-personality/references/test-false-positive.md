# test-multi-identity.py 假阳性说明

## 问题
阶段1 检测到 `存在 unicode 转义序列（如 \u5168...），可能切换失败!`

## 原因
测试脚本直接用正则检查原始文本文件（YAML 未解析状态）：
```python
with open(CONFIG) as f:
    raw = f.read()
if re.search(r'\\u[0-9a-fA-F]{4}', raw):
    fail("存在 unicode 转义序列")
```

kawaii/catgirl 人格使用 YAML 双引号字符串的 `\uXXXX` 语法：
```yaml
kawaii: "You are a kawaii assistant! Use cute expressions like (\u25D5\u203F\u25D5)"
```

YAML 解析器会正确将 `\u25D5` 解码为 `◕`。运行时值是正确的 Unicode 字符。

## 结论
**不影响功能。** 除非你删除了 kawaii/catgirl 人格，否则此警告会一直出现。

## 如果要修复
修改 test-multi-identity.py 阶段1，改用 yaml.safe_load 后检查值，而非检查原始文本：
```python
import yaml
with open(CONFIG) as f:
    cfg = yaml.safe_load(f)
# 检查解析后的值中是否包含未转义的 \u
import json
raw_str = json.dumps(cfg, ensure_ascii=False)
if '\\u' in raw_str:
    fail("解析后的值中存在未转义 unicode")
```
