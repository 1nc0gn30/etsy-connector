<div align="center">

# Etsy Connector `v2.7.0`

Local-first Etsy Open API v3 and Print-on-Demand seller workstation: REST API, CLI, Braille TUI, and Model Context Protocol bridge.

[![Version](https://img.shields.io/badge/version-2.7.0-blue?style=flat-square)](https://github.com/1nc0gn30/etsy-connector)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](./LICENSE)
[![Python](https://img.shields.io/badge/python-%3E%3D3.10-informational?style=flat-square)](./pyproject.toml)
[![Port](https://img.shields.io/badge/loopback-127.0.0.1:8108-lightgrey?style=flat-square)](./server.py)

![Etsy Connector Banner](./banner.png)

</div>

| Loopback `127.0.0.1:8108` | 8 MCP stdio tools |
|---|---|
| 13-tag SEO audit, 140-char title checks | 0% / 12% / 15% Offsite Ads fee tiers |

## 30-Second Quickstart

```bash
# 1. Check daemon, credential, and MCP status
etsy-connector --status

# 2. Start the loopback workstation (127.0.0.1:8108)
python3 server.py --host 127.0.0.1 --port 8108
# or via CLI:
etsy-connector serve --port 8108

# 3. Audit a listing and calculate fees
etsy-connector audit --title "Botanical Wildflower Crewneck Sweatshirt, Cottagecore Floral Gift" --tags "wildflower crewneck,botanical sweatshirt,cottagecore gift" --json
etsy-connector profit --retail 38.99 --pod 15.50 --json
```

```mermaid
flowchart LR
    A["CLI / Braille TUI / MCP Client<br/>(JSON-RPC 2.0 stdio)"] --> B["src/etsy_connector/<br/>seo_engine, pod_bridge,<br/>client (PKCE + v3), taxonomy (8 nodes),<br/>mcp_server (8 tools)"]
    A --> C["Loopback HTTP :8108<br/>web_cockpit + public/ UI<br/>Editorial Ivory / Obsidian Gold"]
    B --> C
    C --> D["/api/audit<br/>/api/profit<br/>/api/pod<br/>/api/search<br/>/api/create-draft"]
```

## What It Does

1. **13-tag and 140-char SEO auditor** — Checks title length (140-char limit), mobile front-loading (first 40 chars), separator hygiene, all-caps penalties, 13-tag completeness, 20-char tag caps, duplicate tags, single-word ratios, description length, and title/tag keyword overlap. Served by `audit_listing` in `src/etsy_connector/seo_engine.py` via CLI `audit` and `POST /api/audit` (markdown variant at `POST /api/seo/report`).
2. **Etsy fee, Offsite Ads, and break-even calculator** — Models `$0.20` listing fee, `6.5%` transaction fee, `3.0% + $0.25` US payment processing, and `0%` / `12%` (`>= $10,000/yr`) / `15%` (`< $10,000/yr`) Offsite Ads tiers. Returns gross revenue, net profit, net margin %, ROI %, and break-even retail price. Served by `calculate_profit` via CLI `profit` and `POST /api/profit`.
3. **Printify and Gelato POD payload builders** — Generates Printify REST API v1 product payloads (blueprint and provider IDs, e.g. `638/29`, `49/29`, `68/26`, `611/3`) and Gelato Ecommerce API v4 localized fulfillment payloads (`productUid`, regional routing). Served by `generate_pod_payload` via CLI `pod` and `POST /api/pod`; catalogs at `GET /api/blueprints`.
4. **Etsy Open API v3 client with OAuth 2.0 PKCE S256** — Generates RFC 7636 PKCE verifiers and challenges, persists credentials atomically with `0600` permissions in `~/.etsy_connector_config.json`, URL-quotes path segments, detects upload MIME types, sanitizes `Content-Disposition` filenames, and requires `confirm=True` (or `--confirm`) for live draft creation, shop updates, and file/image uploads. CLI: `config`, `auth`, `search`, `shop-update`, `draft-digital`.
5. **Loopback workstation at `http://127.0.0.1:8108`** — Editorial Ivory Light and Obsidian Gold Dark 5-tab UI in `public/` with zero external CDN requests, strict loopback `Host` and exact-port `Origin` `403` enforcement, 4 security headers (including CSP), `HEAD` support, `1 MiB` `413` body cap, `400` strict JSON and type validation, and `403` traversal protection. Health at `GET /health` and `GET /api/health`; stats at `GET /api/stats`; taxonomy at `GET /api/taxonomy`; MCP tool list at `GET /api/mcp/tools`.

## CLI and API

### CLI subcommands (`etsy-connector`, `bin/etsy-connector`)

| Command | Purpose |
| :--- | :--- |
| `etsy-connector --status` / `--json` | Daemon, credential, and MCP status; machine-readable manifest with `--json` |
| `etsy-connector serve --port 8108 [--host 127.0.0.1]` | Run REST API and web cockpit (default `127.0.0.1:8108`) |
| `etsy-connector audit --title ... --tags ... [--desc ...] [--json]` | Audit title and 13 search tags |
| `etsy-connector profit --retail 38.99 --pod 15.50 [--ads \| --offsite-ads-rate 0.12] [--json]` | Fees and break-even across 0%, 12%, 15% Offsite Ads |
| `etsy-connector pod --provider printify\|gelato --blueprint ... --title ... [--json]` | Printify or Gelato fulfillment payload |
| `etsy-connector search --keywords ... --limit 5 [--json]` | Active listing search (simulation offline) |
| `etsy-connector auth --key KEYSTRING` / `config --key ...` | OAuth 2.0 PKCE link / save credentials to `~/.etsy_connector_config.json` |
| `etsy-connector shop-update \| draft-digital ... --confirm` | Live writes; dry-run by default |
| `etsy-connector mcp` | Stdio Model Context Protocol server (JSON-RPC 2.0) |
| `etsy-connector desktop [--no-browser]` | Open local workstation in a browser |
| `etsy-connector-tui --once [--json]` / `--status` | Unicode U+2800 Braille live telemetry (`bin/etsy-connector-tui`) |

### HTTP routes (`src/etsy_connector/web_cockpit.py`, via `python3 server.py`)

| Method | Route | Purpose |
| :--- | :--- | :--- |
| `GET`/`HEAD` | `/health`, `/api/health` | Liveness, bound port, version, configured flag |
| `GET`/`HEAD` | `/api/stats` | Audit, profit, POD, and search counters |
| `GET`/`HEAD` | `/api/taxonomy` | 8 seller category taxonomy nodes |
| `GET`/`HEAD` | `/api/mcp/tools` | 8 MCP tool definitions |
| `GET`/`HEAD` | `/api/blueprints[?provider=]` | Printify and Gelato catalogs |
| `POST` | `/api/audit` | `{title, tags[], description}` audit report |
| `POST` | `/api/seo/report` | `{markdown, score, grade}` audit report |
| `POST` | `/api/profit` | `{retail_price, pod_base_cost, shipping_charged, shipping_cost, is_offsite_ads, offsite_ads_rate}` |
| `POST` | `/api/search` | `{keywords, limit, min_price, max_price}` |
| `POST` | `/api/pod` | `{blueprint_key, provider, title, description, tags[], design_image_url, retail_price_usd}` |
| `POST` | `/api/create-draft` | Draft listing (dry-run unless `confirm: true`) |
| `POST` | `/api/credentials` | Save `{api_key, access_token, shop_id}` |
| `GET`/`HEAD` | `/` | Static `public/index.html` cockpit |

### 8 Model Context Protocol (MCP) stdio tools

Start with `etsy-connector mcp` or `PYTHONPATH=src python3 -m etsy_connector.cli mcp`:

| MCP Tool | Purpose |
| :--- | :--- |
| `etsy_search_listings` | Search active Etsy marketplace listings (simulation fallback offline) |
| `etsy_audit_listing_seo` | Audit title (<=140 chars), 13 tags (<=20 chars), duplicates, single-word ratio, description |
| `etsy_calculate_profit_margins` | `$0.20` listing, `6.5%` transaction, `3%+$0.25` processing, `0%/12%/15%` Offsite Ads, break-even |
| `etsy_get_taxonomy_categories` | Seller category taxonomy IDs (8 POD and digital nodes) |
| `etsy_create_draft_listing` | Draft listing (`confirm=true` required for live writes; dry-run by default) |
| `etsy_upload_listing_image` | Mockup PNG/JPG/WebP upload (`confirm=true` required for live writes; dry-run by default) |
| `etsy_get_shop_details` | Shop profile, active listing counts, review metrics |
| `etsy_generate_pod_payload` | Printify REST API v1 or Gelato Ecommerce API v4 fulfillment payloads |

## Testing

```bash
PYTHONPATH=src pytest -q tests
```

Covers REST routes and guards (`tests/test_api.py`), bind host (`tests/test_bind_host.py`), client simulation (`tests/test_client.py`), CLI and TUI manifests (`tests/test_cli.py`), dry-run live-write safety (`tests/test_live_safety.py`), MCP tools (`tests/test_mcp.py`), SEO auditor (`tests/test_seo.py`), and static traversal (`tests/test_static_traversal.py`).

<details>
<summary>Repository tree</summary>

```
.
├── banner.png                      # hero banner (referenced above)
├── assets/hero-banner.svg           # alternate hero banner asset
├── server.py                        # launcher: python3 server.py --host 127.0.0.1 --port 8108
├── bin/
│   ├── etsy-connector               # CLI launcher (mcp, serve, status, desktop, audit, profit, pod, search, config, auth, shop-update, draft-digital)
│   └── etsy-connector-tui           # Braille telemetry TUI (--once, --status, --json)
├── src/etsy_connector/
│   ├── __init__.py                  # version 2.7.0
│   ├── cli.py                       # argument parser and subcommands
│   ├── web_cockpit.py               # loopback REST API + cockpit (127.0.0.1:8108)
│   ├── mcp_server.py                # 8 JSON-RPC 2.0 stdio tools
│   ├── seo_engine.py                # 13-tag audit + fee calculator
│   ├── pod_bridge.py                # Printify + Gelato payloads
│   ├── taxonomy.py                  # 8 category nodes
│   └── client.py                    # Etsy Open API v3 + PKCE S256
├── public/
│   ├── index.html                   # Editorial Ivory / Obsidian Gold 5-tab UI
│   └── assets/banner.png
├── tests/                           # pytest suite (run: PYTHONPATH=src pytest -q tests)
├── package.json                     # scripts: start, serve (port 8108); test
└── pyproject.toml                   # requires-python >=3.10, zero dependencies
```

</details>

## License and Support

- MIT License — see [LICENSE](./LICENSE).
- Engineered by Neal Frazier Tech (@1nc0gn30) · NullAI Platform — [GitHub](https://github.com/1nc0gn30/etsy-connector) · [NullAI](https://nullai.tech)
- Optional support: [Buy Us a Coffee (Stripe)](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X) · Solana tip: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`
