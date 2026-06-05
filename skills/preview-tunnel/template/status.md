# 检查预览状态模板

```bash
# 检查 Tunnel 进程
ps aux | grep cloudflared | grep -v grep

# 检查后端进程
ps aux | grep 'server\\.js' | grep -v grep

# 检查前端进程
ps aux | grep vite | grep -v grep

# 检查端口
ss -tlnp | grep -E ':3000|:5173'
```

## 输出解读

| 进程存在 | 端口开放 | 意义 |
|----------|----------|------|
| ✅ Tunnel | ✅ 5173 | 预览正常 |
| ❌ Tunnel | ✅ 5173 | 前端在跑但无公网入口 |
| ❌ Tunnel | ❌ 5173 | 未启动预览 |
| ✅ Tunnel | ❌ 5173 | 异常：Tunnel 存活但目标服务挂了 |
