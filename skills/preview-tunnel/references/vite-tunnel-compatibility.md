# Vite + Cloudflare Tunnel 兼容性

> 2026-06-06 经验沉淀

## 现象

用 `cloudflared tunnel --url http://localhost:5173` 暴露 Vite 开发服务器后，公网访问返回：

```
Blocked request. This host ("xxx.trycloudflare.com") is not allowed.
To allow this host, add "xxx.trycloudflare.com" to `server.allowedHosts` in vite.config.js.
```

## 原因

Vite 5+ 默认检查 `Host` 头，拒绝未显式允许的主机名。

## 修复

`vite.config.js` 中必须同时设置两项：

```js
export default defineConfig({
  server: {
    host: true,          // 监听所有网络接口
    allowedHosts: true,  // 允许任意 Host 头（含 Cloudflare 动态域名）
  },
})
```

- `host: true` — 让 Vite 监听 `0.0.0.0`，而非仅 localhost
- `allowedHosts: true` — 放开 Host 头校验（或者指定具体域名列表）
- 用 `.env` 或额外 `allowedHosts: ['.trycloudflare.com']` 也可，但 `true` 最便捷

## 关联

- Cloudflare Tunnel 命令：`cloudflared tunnel --url http://localhost:PORT`
- 临时链接格式：`https://*.trycloudflare.com`
- Tunnel 进程需要持续运行，kill 后链接失效
