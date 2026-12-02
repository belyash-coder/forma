# FORMA 0.18 alpha — Coolify
Deploy as a Dockerfile application from main, root directory /, port 8000.
Use HTTPS. Set runtime secrets FORMA_PASSWORD (random >=16 chars), OPENROUTER_API_KEY, OPENROUTER_MODEL (exact OpenRouter model ID). Never commit secrets.
Mount persistent storage at /data, writable by UID 10001. Health check /health. Back up /data using SQLite-safe backups.
The public GitHub Pages demo remains separate; only the VPS origin supports API requests. API uses bearer authentication; no cross-origin access. Limit OpenRouter key budget.
This alpha includes authenticated chat and record endpoints. It is not a validated training program generator. No real workouts until tests of safety, persistence and connectivity pass.
