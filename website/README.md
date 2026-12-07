# website

Static site built with Vite and TypeScript.

- `npm ci`, then `npm run build` (projects results into public/data.json, then writes dist/).
- `npm run check`: compares the projected data with the run files.
- `npm run preview`: serves dist/ on 127.0.0.1.
- SITE_BASE sets the base path (default `./`).
- tools/check_export.py recomputes a downloaded export: `python3 tools/check_export.py <export.json>`.
