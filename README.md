# Levian Downloader

**Download Anything. Effortlessly.**

One platform. Multiple social networks. Download your favorite content with ease.

Levian Downloader is a **Multi-Platform Social Media Downloader** powered by a dual-engine pipeline:
- **Primary Engine:** `universalDownloader` (Node.js / Express) covering 18 social & media endpoints.
- **Backup Engine:** Modular **F2** architecture (`conf`, `crawlers`, `dl`, `apps`) for automatic fallback, streaming download proxy, and native Weibo / Bilibili support.

---

## Features

- **Dual-Engine Resilience:** Every extraction hits the Primary `universalDownloader` engine first and automatically falls back to the **F2 Backup Engine** if primary extraction fails or is unavailable.
- **20 Supported Platforms:** TikTok, YouTube, Instagram, Facebook, X (Twitter), Threads, Reddit, Pinterest, Spotify, SoundCloud, LinkedIn, Bluesky, CapCut, Dailymotion, Kuaishou, Snapchat, Tumblr, Terabox, Weibo, and Bilibili.
- **Format Filtering & Stream Proxy:** Filter Video, Audio, and Image formats, copy direct URLs, or stream downloads through the SSRF-validated `/api/v1/download` proxy.
- **Local Extraction History:** Slide-over history drawer stored locally in your browser.
- **Interactive REST API:** Full OpenAPI / Swagger UI at `/docs` and ReDoc at `/redoc`.

---

## Architecture

```text
d:\levian\
├── engines/
│   └── universal_downloader/      # Primary Engine (Node.js Express microservice, port 3000)
├── backend/
│   ├── config.py                  # Levian Downloader metadata & env settings
│   ├── main.py                    # FastAPI app, static hosting, /health
│   ├── services/
│   │   ├── universal_client.py    # Primary universalDownloader async adapter & normalizer
│   │   └── orchestrator.py        # Primary -> F2 Backup fallback orchestrator
│   ├── api/
│   │   ├── schemas.py             # Pydantic request/response models
│   │   └── routes.py              # /api/v1/info, /platforms, /extract, /download
│   └── f2_core/                   # Backup F2 Architecture (untouched modular layers)
│       ├── conf/app_config.py     # 20-platform registry & headers
│       ├── crawlers/base_crawler.py # Async HTTP crawler with retry support
│       ├── dl/base_downloader.py  # Safe streaming proxy & filename sanitizer
│       └── apps/                  # URL detector & F2 extraction handlers
├── frontend/
│   ├── index.html                 # Levian Downloader UI
│   ├── assets/favicon.svg         # Levian geometric download mark
│   ├── css/styles.css             # Dark Navy + Electric Blue + Cyan theme
│   └── js/app.js                  # Interactive frontend logic
├── start.ps1                      # Launches both Primary Engine and Levian Downloader
├── docs/API.md                    # REST API reference
├── Dockerfile                     # Levian Downloader FastAPI + F2 image
├── docker-compose.yml             # Orchestrates Primary Engine + Levian Downloader
├── render.yaml                    # Render deployment blueprint
└── vercel.json                    # Vercel routing configuration
```

---

## Quick Start (Local)

### 1. Install dependencies

```powershell
# Python backend + F2 backup
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt

# Node.js primary engine (universalDownloader)
cd engines\universal_downloader
npm install
cd ..\..
```

### 2. Run both services

```powershell
.\start.ps1
```

Or run them in two terminals:
```powershell
# Terminal 1 (Primary Engine on port 3000)
cd engines\universal_downloader; node index.js

# Terminal 2 (Levian Downloader + F2 Backup on port 8000)
.\.venv\Scripts\uvicorn.exe backend.main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser.
Interactive API documentation is available at **http://localhost:8000/docs**.

---

## Docker Deployment

```bash
docker compose up --build -d
```

Starts both `levian-primary-engine` (internal port `3000`) and `levian-downloader` (exposed port `8000`).

---

## API Documentation

See [docs/API.md](docs/API.md) for endpoint contracts and `curl` examples, or visit `/docs` while the server is running.

---

&copy; 2026 Levian Downloader. All rights reserved.
