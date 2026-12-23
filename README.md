# fabriture.com

Static site of Fabriture (furniture studio, Lviv). Served by GitHub Pages from `docs/`.

- `gen/build.py` builds `docs/` from the approved prototype artboards in `gen/proto/` (+ `gen/services.json`, `gen/config.json`, `gen/static/`).
- `docs/img/works/` holds the work photos (preset v5, full + `-s` thumbs) — the photo source of truth; the build keeps it.
- Contacts: set `phone` / `telegram` / `viber` / `whatsapp` in `gen/config.json` (null = hidden). Cloudflare Web Analytics token: `cf_analytics_token`.
- Rebuild: `python3 gen/build.py`
- English: `gen/i18n/en.json` (site) and the second text of every `T(ua, en)` in `gen/mebli.py`; terms = the shared glossary. Pictures of the English app: `gen/shots/mebli-screens-en.mjs` → `docs/img/mebli/en/`, ring places in `RINGS`.
- New language: `gen/i18n/<lang>.json` + `LANGS` in `build.py` (the build prints missing strings).
- Service pages: `gen/types.json` sorts photo keys by what the photo shows; add new photos there. Fonts are our own copy (`gen/static/fonts`). About page drawings: `gen/static/shliakh.js`.
- Add-on card in the shop: set `mebli.addon_sale` to true in `gen/config.json` once the $39 add-on can be bought.
- Watermark: `gen/watermark.py` stamps new full-size work photos once.
