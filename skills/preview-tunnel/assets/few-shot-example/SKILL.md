---
name: 预览隧道 few-shot 示例
description: 完整展示预览隧道 skill 的一次典型使用——为 requirements-pool 项目打开预览。
---

# 示例：打开 requirements-pool 预览

## 用户输入

```
使用 预览隧道 为 requirements-pool 打开预览链接
```

## 技能输出

### 步骤 1：杀残留

```bash
ps aux | grep -E 'server\\.js|vite' | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null
```

✅ 无残留进程

### 步骤 2：启动后端

```bash
cd /mnt/c/Documents/Repertory/personal/requirements-pool
pnpm dev:backend &
```

等待 3 秒... 验证后端：
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/health
# → 200 ✅
```

### 步骤 3：启动前端

```bash
cd /mnt/c/Documents/Repertory/personal/requirements-pool/frontend
pnpm run dev &
```

等待 3 秒... 验证前端：
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:5173/
# → 200 ✅
```

### 步骤 4：启动 Tunnel

```bash
cloudflared tunnel --url http://localhost:5173 &
```

等待 5 秒... 提取链接：
→ `https://flyer-recall-adaptor-add.trycloudflare.com` ✅

### 步骤 5：验证公网

```bash
curl -s -o /dev/null -w "%{http_code}" https://flyer-recall-adaptor-add.trycloudflare.com/
# → 200 ✅
```

### 完成

预览链接：**https://flyer-recall-adaptor-add.trycloudflare.com**

## 关闭示例

### 用户输入

```
使用 预览隧道 关闭预览
```

### 技能执行

```bash
ps aux | grep -E 'cloudflared|node server\\.js|vite' | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null
```

验证：
```bash
curl -s http://localhost:3000/health    # → curl: (7) 拒绝连接 ✅
curl -s http://localhost:5173/          # → curl: (7) 拒绝连接 ✅
```

### 完成

预览已关闭 ✅（三杀完成）
