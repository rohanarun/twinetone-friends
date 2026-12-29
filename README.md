# Twintone Friends — 100 Famous 3D Avatars

A standalone Render web service styled after `getsupers.com/friends` (Cabinet Grotesk editorial white/black UI + full-screen Three.js 3D chat stage), featuring **100 famous real people** to chat with in 3D.

Designed to run as a subdomain on `twinetone.com` (e.g., `friends.twinetone.com`) alongside `app.twinetone.com`.

## Features
- **100 Famous Real-People Characters** across Science, History, Music, Philosophy, Literature, Art, Sports, Exploration, and Business (`data/friends_catalog.json.gz`).
- **3D Avatar Stage on Every Character**:
  - Serves rigged `.glb` models where bundled (`data/friends_3d/*.glb`) via Three.js `GLTFLoader`.
  - Automatically renders an articulated, trait-customized Three.js 3D humanoid avatar (`buildProcedural3DAvatar`) for every remaining character—with gaze tracking, drag-to-rotate, blinking, talking lip animation, and 12 mood animations (`wave`, `happy`, `excited`, `laugh`, `think`, `surprised`, `proud`, `nod`, `sad`, `angry`, `dance`, `bow`).
- **In-Character AI Chat + Voice**:
  - Set `OPENROUTER_API_KEY` on Render for live LLM responses (`FRIENDS_CHAT_MODEL`, default `openai/gpt-oss-120b`), with a character-aware local fallback if no key is set.
  - Built-in browser Voice toggle (`speechSynthesis`) synced to avatar talking motion.
- **Create Custom 3D Avatars** via the `+ Create Avatar` modal (`POST /api/friends/create`).

## Local Development
```bash
pip install -r requirements.txt
python3 app.py
# Open http://localhost:10000
```

Run tests:
```bash
python3 tests/test_app.py -v
```

## Deploy to Render
1. Push this directory to a GitHub repository.
2. In the Render Dashboard, click **New + -> Blueprint** (uses `render.yaml`) or **New + -> Web Service** (Docker runtime, port `10000`, health check `/healthz`).
3. Set environment variables:
   - `OPENROUTER_API_KEY`: your OpenRouter API key (for live AI replies)
   - `FRIENDS_PUBLIC_ORIGIN`: `https://friends.twinetone.com` (or your chosen subdomain)
   - `TWINTONE_APP_URL`: `https://app.twinetone.com`
4. Note your Render service hostname (e.g., `twinetone-friends.onrender.com`).

## DNS Setup for a Subdomain on `twinetone.com`
1. In Render: open your `twinetone-friends` service -> **Settings -> Custom Domains -> Add Custom Domain** -> enter `friends.twinetone.com` (or `avatars.twinetone.com`).
2. In your DNS provider (e.g., Cloudflare, Namecheap, Route 53, GoDaddy) for `twinetone.com`:
   - **Add a `CNAME` record**:
     - **Type**: `CNAME`
     - **Name / Host**: `friends` (or `avatars`)
     - **Target / Value**: `<your-service>.onrender.com` (exact hostname shown in Render)
     - **TTL**: Auto or `60`
   - **If using Cloudflare**: set Proxy status to **DNS only (grey cloud)** until Render issues the SSL certificate, then you can switch to Proxied (orange cloud) with SSL/TLS mode set to **Full** (or **Full (strict)**).
   - **Remove any conflicting `A` or `AAAA` records** for that exact subdomain (`friends`), because Render routes over IPv4 via the CNAME and leftover AAAA records break TLS/routing.
   - Leave `app.twinetone.com` untouched so your main Twintone app stays unaffected.
3. Back in Render, click **Verify** on the custom domain. TLS provisioning usually completes within 1–5 minutes once DNS propagates.
