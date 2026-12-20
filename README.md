# fabriture.com

Static site of Fabriture (furniture studio, Lviv). Served by GitHub Pages from `docs/`.

- `gen/build.py` builds `docs/` from the approved prototype artboards in `gen/proto/` (+ `gen/services.json`, `gen/config.json`, `gen/static/`).
- `docs/img/works/` holds the work photos (preset v5, full + `-s` thumbs) — the photo source of truth; the build keeps it.
- Contacts: set `phone` / `telegram` / `viber` / `whatsapp` in `gen/config.json` (null = hidden). Cloudflare Web Analytics token: `cf_analytics_token`.
- Rebuild: `python3 gen/build.py`
