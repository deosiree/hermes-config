---
name: dev-preview
description: Get external preview URLs for local/dev servers using Cloudflare Tunnel. Install, configure, and troubleshoot quick tunnels for sharing development work via phone or remote access.
---

# Dev Preview (Cloudflare Tunnel)

Get a temporary public HTTPS URL for any local development server — useful for previewing via phone, sharing with others, or remote verification.

## Trigger

`预览`、`tunnel`、`穿透`、`Cloudflare Tunnel`、`外网访问`

## Installation (WSL / Linux)

### Standard (if GitHub is reachable)

```bash
curl -fsSL https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb -o /tmp/cloudflared.deb
sudo dpkg -i /tmp/cloudflared.deb
```

### Fallback (GitHub blocked — China network etc.)

Download via Windows PowerShell from WSL:

```bash
cd /mnt/c/Users/Administrator/Downloads
powershell.exe -Command "Invoke-WebRequest -Uri 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64' -OutFile 'cloudflared-linux' -TimeoutSec 60"
cp /mnt/c/Users/Administrator/Downloads/cloudflared-linux /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared
cloudflared version
```

### Verify

```bash
cloudflared version
# Expected: cloudflared version 2026.x.x
```

## Usage — Quick Tunnel

```bash
# Tunnel to any local service
cloudflared tunnel --url http://localhost:3000
```

Output will show a URL like:
```
https://xxx-yyy-zzz.trycloudflare.com
```

## Common Pitfalls

### 1. Vite/React dev server blocks external hosts

Vite responds with HTTP 403 for non-`localhost` hosts by default. Fix in `vite.config.js`:

```js
export default defineConfig({
  server: {
    host: true,          // allow all network interfaces
    allowedHosts: true,  // allow any Host header (required for tunnel)
    // ...
  }
})
```

After changing config, **restart the Vite dev server** for changes to take effect.

### 2. Port already in use

```bash
# Find what's using the port
lsof -i :5173
# Or
ss -tlnp | grep 5173

# Kill the process
kill -9 <PID>
```

### 3. Tunnel exits immediately

Make sure the target service (Express, Vite, etc.) is already running **before** starting the tunnel. The tunnel proxies to a running service — it doesn't start one.

## Background Tunnel (long-lived)

```bash
# Start in background (use Hermes terminal with background=true)
cloudflared tunnel --url http://localhost:5173
```

The tunnel stays alive until killed. The URL changes each time you restart.

## Architecture: Dev Preview + Production

```
Development (Mini PC):
  Service (localhost:PORT)
    → Cloudflare Tunnel (quick, no account)
    → https://xxx.trycloudflare.com  ← preview URL

Production (Netlify / VPS):
  Git push → automatic build → production domain
```

Quick tunnels have **no uptime guarantee** — for production, use named tunnels with a Cloudflare account, or deploy to Netlify/Vercel.

## Moving Hermes to New Machine

When migrating Hermes to a new mini PC:

1. Copy `/usr/local/bin/cloudflared` along with the rest of binaries
2. Or reinstall using the fallback method above
