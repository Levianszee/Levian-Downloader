# Levian Downloader API Documentation

**Service:** Levian Downloader (`Multi-Platform Social Media Downloader`)
**Architecture:** Primary `universalDownloader` + Backup `F2`
**Base URL:** `http://localhost:8000`
**Interactive OpenAPI Docs:** `/docs` (Swagger UI) and `/redoc` (ReDoc)

---

## Endpoints

### 1. Health Check
`GET /health`

```bash
curl -s http://localhost:8000/health
```

**Response (`200 OK`):**
```json
{
  "status": "ok",
  "service": "Levian Downloader",
  "version": "2.1.0",
  "architecture": "Primary universalDownloader + Backup F2"
}
```

---

### 2. Application Metadata & Engine Status
`GET /api/v1/info`

Returns Levian Downloader metadata plus live status for both the Primary Engine (`primary_universal_downloader`) and Backup Engine (`backup_f2_core`).

```bash
curl -s http://localhost:8000/api/v1/info
```

---

### 3. Supported Platforms
`GET /api/v1/platforms`

Lists all 20 social networks registered in `backend/f2_core/conf/app_config.py`, including their `primary_endpoint` and `f2_app` backup handler.

```bash
curl -s http://localhost:8000/api/v1/platforms
```

---

### 4. Extract Media Metadata & Formats
`POST /api/v1/extract`

Tries the Primary `universalDownloader` engine first. If the primary engine fails or returns no downloadable streams, automatically falls back to the **F2 Backup Engine** and sets `"fallback_used": true`.

```bash
curl -s -X POST http://localhost:8000/api/v1/extract \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

**Response fields include:**
- `engine_used`: `"primary_universal"` or `"backup_f2"`
- `engine_mode`: human-readable description of the engine that resolved the request
- `fallback_used`: `true` if the F2 Backup Engine took over after a primary failure
- `formats`: normalized list of downloadable `video`, `audio`, and `image` entries

---

### 5. Stream Download Proxy
`GET /api/v1/download?media_url=<encoded_url>&filename=<name>&ext=<ext>`

Validates the remote media URL against private/loopback SSRF targets and streams the asset with a sanitized `Content-Disposition: attachment` header.
