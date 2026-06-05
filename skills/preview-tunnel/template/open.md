# 打开预览模板

```bash
# 1. 杀残留
ps aux | grep -E 'server\\.js|vite' | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null

# 2. 启动后端
cd /mnt/c/Documents/Repertory/personal/{{PROJECT_NAME}}
pnpm dev:backend &

# 3. 验证后端
sleep 3
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/health

# 4. 启动前端
cd /mnt/c/Documents/Repertory/personal/{{PROJECT_NAME}}/frontend
pnpm run dev &

# 5. 验证前端
sleep 3
curl -s -o /dev/null -w "%{http_code}}" http://localhost:5173/

# 6. 启动 Tunnel
cloudflared tunnel --url http://localhost:5173 &

# 7. 提取链接（从输出中 grep trycloudflare.com）
# 8. 验证公网
curl -s -o /dev/null -w "%{http_code}}" https://{{TUNNEL_URL}}/
```

**变量说明**:
- `{{PROJECT_NAME}}` — 项目目录名（如 `requirements-pool`）
- `{{TUNNEL_URL}}` — cloudflared 输出的 `https://***.trycloudflare.com`
