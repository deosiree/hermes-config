# 关闭预览模板（三杀）

```bash
# 一条命令三杀
ps aux | grep -E 'cloudflared|node server\\.js|vite' | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null
```

## 验证

```bash
curl -s http://localhost:3000/health    # 应拒绝连接（7 或 000）
curl -s http://localhost:5173/          # 应拒绝连接（7 或 000）
```

## 边界情况

- 如果 `cloudflared` 已经退出了，三杀仍然安全（kill 不存在的进程不会报错）
- 如果后端不是 `node server.js`（如 FastAPI/uvicorn），调整 grep 模式为 `uvicorn|gunicorn`
