---
name: ang-hui-weekly-report
description: 为昂惠生成工作周报，可选输出图文版或带语音的双人播客视频。读取飞书文档《达人BD每日工作记录》，提取本周内容聚合后输出。触发词：周报、weekly report、生成周报、昂惠周报、播客周报、周报视频。
version: 2.0.0
tags: [周报, weekly-report, feishu, ang-hui, podcast, video]
---

# 昂惠周报生成 (ang-hui-weekly-report)

> 来源：deosiree/cursor-config → md-skills/昂惠的工作周报 + 文档转播客

## 双模式

| 模式 | 产出 | 适用场景 |
|:-----|:-----|:---------|
| **图文周报** | Markdown 四段结构文件 | 日常汇报、存档 |
| **播客视频** | 双人对话MP3 + 带画面的MP4 | 群内分享、同步 |

## 流程

### 步骤 0：判断模式

用户说"生成周报" → 图文模式（默认）
用户说"视频"、"播客"、"语音"、"听" → 播客视频模式

### 步骤 1：从飞书API读取文档

通过 Feishu OpenAPI 获取「达人BD每日工作记录」全文：

```python
# 1. 从 .env 读取凭证
source /home/deii/.hermes/.env

# 2. 获取 tenant_access_token
curl -s -X POST 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal' \
  -H 'Content-Type: application/json' \
  -d "{\"app_id\": \"$FEISHU_APP_ID\", \"app_secret\": \"$FEISHU_APP_SECRET\"}"

# 3. 读取文档原始内容
GET https://open.feishu.cn/open-apis/docx/v1/documents/IbuLwEv7fituvMkrSaWc86CjncX/raw_content
Authorization: Bearer {token}
```

- 文档 URL：`https://zru9fxhvq5.feishu.cn/wiki/IbuLwEv7fituvMkrSaWc86CjncX`
- 标题：达人BD每日工作记录
- doc_token：`IbuLwEv7fituvMkrSaWc86CjncX`
- 注意：env 文件访问受 `read_file` 保护，需通过 `source` 命令加载

### 步骤 2：提取目标周内容

从文档全文定位目标周（如 "6.1-6.5第一周6月"），提取该周标题至下一周标题之间的所有内容。

文档结构示例：
```
# 标题
## 6.1-6.5第一周6月（周标记）
周一
{content}
周二
{content}
...
## 5.25-5.29第四周
...
```

提取规则：
- 周标记格式：`MM.DD-MM.DD` 或 `入职第X周MM.DD-MM.DD`
- 周一到周五的每项工作内容为一条
- 同步提取"下周计划"和策略段内容

### 步骤 3：聚合工作内容

按领域合并，最终 ≤10 条：

| 领域 | 说明 |
|------|------|
| 抖音bd | 达人建联、挂车、直播带货 |
| 小红书pr | 种草达人、费用、笔记审核 |
| 综合达人运营 | 寄样跟进、出稿催稿 |
| 会议 | 种草投放会议、拉齐会 |
| 通用运营 | 周报、复盘、计划编制 |

**特殊周处理**（入职第一/二周，含"了解""学习"等词）：
- 工作总结用资深BD措辞改写（推进/梳理/产出）
- 工作内容项保留飞书原文
- 领域标记为"入职融入"

### 步骤 4A（图文模式）：生成周报

四段结构 + 资深BD口吻（避免"了解/学习/构思"，用"推进/梳理/产出/完成"）：

```markdown
# 昂惠的工作周报

## 一、本周工作总结
{按领域总结，每领域1-2句，保留关键数字}

## 二、本周工作内容
{按领域分组列出，每条含（进展XX%）}

## 三、需要协调与帮助
{提取阻塞项：待审批费用、跟催出稿等}

## 四、下周工作计划
{从文档"下周计划"提取，无则根据本周进度推断}

## 附件说明
* --

## 图片说明
* --
```

### 步骤 4B（播客视频模式）：生成双人播客 + 视频

#### 子步骤 B1：写播客朗读稿

格式：**主播** Xiaoxiao × **嘉宾** Yunjian 双人对话

结构：
```
## 卷首要点
{1-2条结论 + 场景钩子}

## 一/二/三/四、{主题}
### 铺垫
**主播**：{抛出话题}
**嘉宾**：{展开解释}
[停顿]

### 追问
**主播**：{追问}
**嘉宾**：{深入回答}
[停顿]

## 卷尾·快问快答（K题）
**主播**：快问一，{问题}
**嘉宾**：{答案}
[停顿]
...
```

文件命名：`播客朗读稿-{主题}.md`

#### 子步骤 B2：生成MP3音频

使用 edge-tts CLI（系统已安装 7.2.7）：

```python
# 逐段合成
角色映射：主播 → zh-CN-XiaoxiaoNeural，嘉宾 → zh-CN-YunjianNeural
语速：+0%
停顿：600ms（ffmpeg anullsrc）
合并：ffmpeg concat
```

**依赖检查：**
- `edge-tts --version` → 7.2.7 ✅
- `ffmpeg -version` → 可用 ✅
- 不需要 pydub（直接用 ffmpeg concat 替代）

输出：`完整版-{主题}-搭档聊天.mp3`

#### 子步骤 B3：生成视频

用 ffmpeg 创建带画面的视频（含字幕卡片）：

```python
W, H = 1280, 720
BG_COLOR = "0x1a1a2e"
TITLE_COLOR = "0xe94560"

# 封面（5s）
drawtext 标题 + 日期

# 内容页（每段约20s）
# 每段显示：领域标题 + 3-4条bullet points

# 片尾（8s）
# "感谢收听" + "下周再见"

# 拼接：ffmpeg concat + 音频映射
```

输出：`{主题}视频-{日期}.mp4`

### 关键约束

- 周报口吻：资深BD，体现对公司价值
- 工作内容项保留飞书原文，不编造
- 本周写进度百分比，下周不写
- 播客中嘉宾使用类比/数字降维解释
- 直接执行完整流程，不请求检查点确认
- 视频使用深色背景 + 白色/红色文字，简洁清晰

## 资源索引

| 路径 | 用途 |
|:-----|:-----|
| `references/feishu-api-auth.md` | Feishu API 认证与文档读取（可选） |
| `scripts/gen-podcast-audio.py` | 播客朗读稿 → MP3（edge-tts + ffmpeg） |
| `scripts/gen-podcast-video.py` | MP3 + 文字卡片 → MP4 |

## 边界条件

| 条件 | 处理 |
|:-----|:-----|
| 飞书文档无法访问 | 检查 .env 凭证和网络 |
| 文档中找不到目标周 | 列出文档中所有可用周范围 |
| 目标周内容为空 | 报错提示飞书文档该周无记录 |
| edge-tts 失败 | 检查网络连接，确认 voice 参数 |
| 播客朗读稿 validate 不通过 | 检查 frontmatter 和角色行格式 |
