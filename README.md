# MetroCheck

**First-pass screening for Indian Legal Metrology packaging declarations on e-commerce listings and packaging text.**

MetroCheck is a decision-support web app: it collects listing or packaging text, extracts labeled fields (MRP, net quantity, manufacturer, origin, dates), runs a configurable rule checklist, and keeps a human in the loop for confirm / reject / needs-review — with JSON or PDF reports.

> **Not a legal authority.** Automated findings are potential issues only. A human reviewer must confirm before any enforcement conclusion.

---

## The problem

Under India’s Legal Metrology framework for packaged commodities, shoppers should see declarations such as MRP, net quantity, manufacturer/packer, country of origin, and manufacturing or expiry/best-before dates. On e-commerce pages those facts are often buried, paraphrased, or missing. Manually opening thousands of listings does not scale.

This repo implements a **prototype screener**: DemoMart (a local fake storefront), optional live URL scrape, optional OCR, precision-first regex extraction with optional DistilBERT NER fallback, a small JSON rule engine, SQLite history, and a React dashboard.

---

## Features (as implemented)

- **Inputs:** product URL, packaging image upload, pasted page/OCR text, built-in demo samples, or DemoMart product URLs (`POST /api/scan/*`)
- **Collect:** best-effort scrape via `requests` + BeautifulSoup/`lxml`; optional Playwright Chromium when plain HTTP is blocked; optional Tesseract OCR for images
- **Extract:** seven fields — `product_name`, `mrp`, `net_quantity`, `manufacturer`, `country_of_origin`, `manufacturing_date`, `expiry_date` — via regex, optional local NER, or **hybrid** (default: regex first, NER fills misses, conflicts → `ambiguous`)
- **Rules:** configurable presence / any-of / confidence / ambiguous checks from `backend/data/rules.json` (7 prototype rules)
- **Review:** per-finding and per-product human review actions; compliance score for prioritization only
- **Reports:** JSON and PDF (`reportlab`) via `POST /api/products/:id/report`
- **DemoMart:** 117 local product pages under `/demo/` (including regex-blind paraphrased listings for the NER demo)
- **Dashboard:** React + Vite UI (scan, catalog/history, rules reference) with `/api` proxied to Flask in dev

---

## Architecture

```mermaid
flowchart TB
  UI[React dashboard :5173]
  API[Flask API + DemoMart :5000]
  FE[frontend/dist optional]
  DB[(SQLite under DATA_DIR)]

  UI -->|/api proxy| API
  FE -.->|npm run build| API
  API --> DB

  subgraph pipeline [Scan pipeline]
    IN[URL / image / text / sample]
    COL[Scrape or OCR]
    EX[Regex ± NER hybrid]
    RU[rules.json engine]
    IN --> COL --> EX --> RU
  end

  API --> pipeline
```

Longer module notes: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Plain-language walkthroughs: [docs/01-what-is-this.md](docs/01-what-is-this.md) onward.

---

## Tech stack

| Layer | Choice |
|-------|--------|
| Frontend | React 18, Vite 5, Framer Motion, Lucide |
| Backend | Flask 3, Flask-CORS, python-dotenv |
| Persistence | SQLite (`DATA_DIR`, default `backend/data`) |
| HTML parse | BeautifulSoup4 + lxml |
| HTTP / browser | requests; optional Playwright |
| OCR | Optional system Tesseract + `pytesseract` / Pillow |
| Field extract | Regex patterns; optional DistilBERT NER (`transformers` / torch via `requirements-ml.txt`) |
| Reports | ReportLab PDF + JSON |
| Tests | pytest (CI: Python 3.11) |

---

## Setup

**Requirements:** Python **3.11+** (3.12 works locally; GitHub Actions uses 3.11), Node.js 18+ for the dashboard.

### Backend

```bash
cd backend
python3 -m venv .venv
# Windows: py -3 -m venv .venv && .\.venv\Scripts\Activate.ps1
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional — defaults already bind 127.0.0.1:5000
python run.py
```

- Health: http://127.0.0.1:5000/api/health  
- DemoMart: http://127.0.0.1:5000/demo/  
- Without DistilBERT weights, expect `"ner_available": false`; hybrid still runs on regex.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard: http://127.0.0.1:5173/ (Vite proxies `/api` → `:5000`).

Windows helpers from the repo root: `.\start-backend.ps1`, `.\start-frontend.ps1`, or `.\START-EVERYTHING.ps1` (uses `backend\.venv` when present).

### Optional: one origin

```bash
cd frontend && npm install && npm run build
```

Restart Flask. `/` then serves the built SPA when `frontend/dist` exists; otherwise `/` returns the JSON service card. `GET /api/about` is always the service card.

### Optional: NER weights

Weights are not on GitHub (`backend/app/ml/ner_model/model.safetensors`, gitignored). Regex, DemoMart, rules, and PDF reports work without them.

```bash
cd backend
pip install torch --index-url https://download.pytorch.org/whl/cpu   # or a GPU build
pip install -r requirements-ml.txt
python -m app.ml.make_dataset
python -m app.ml.train_ner
```

Set `EXTRACTOR_MODE=hybrid` (default), `ner`, or `regex`. See `notebooks/train_ner.ipynb`.

### Optional: Tesseract OCR

Install the Tesseract engine, then `pip install pytesseract`. Health reports `ocr_tesseract_available`.

### Tests

No torch and no secrets required:

```bash
cd backend
source .venv/bin/activate
pip install pytest
cd ..
python -m pytest backend/tests -q
```

CI runs the same under `.github/workflows/pytest.yml` with `SKIP_NER_TRAIN=1`.

---

## Usage examples

### Health

```bash
curl -s http://127.0.0.1:5000/api/health
```

### Scan a built-in sample

```bash
curl -s -X POST http://127.0.0.1:5000/api/scan/sample \
  -H 'Content-Type: application/json' \
  -d '{"sample_id":"honey_complete"}'
```

Other sample ids include `oil_missing_origin`, `chips_sparse`, `conflict_mrp`, plus every DemoMart slug.

### Scan pasted text

```bash
curl -s -X POST http://127.0.0.1:5000/api/scan/text \
  -H 'Content-Type: application/json' \
  -d '{"name":"Demo honey","page_text":"Product Name: Demo Honey MRP Rs. 199 Net Quantity: 500 g Manufactured by: Demo Farms Country of Origin: India Mfg Date: 01/2025 Best Before: 01/2027"}'
```

### Scan a DemoMart URL (API must be running)

```bash
curl -s -X POST http://127.0.0.1:5000/api/scan/url \
  -H 'Content-Type: application/json' \
  -d '{"url":"http://127.0.0.1:5000/demo/dp/hive-organic-honey-500g"}'
```

Useful DemoMart pages: honey (complete) `hive-organic-honey-500g`, oil (missing origin) `pure-groundnut-oil-1l`, chips (sparse) `crunchyco-spicy-chips-50g`, regex-blind atta `golden-grain-atta-5kg`.

A live Amazon/Flipkart URL that returns **422** with `marketplace_blocked` hit a bot wall — paste page text or stay on DemoMart.

### Review and report

```bash
# After a scan, use product id and finding id from the response:
curl -s -X POST http://127.0.0.1:5000/api/findings/<finding_id>/review \
  -H 'Content-Type: application/json' \
  -d '{"action":"confirm","comment":"checked"}'

curl -s -X POST http://127.0.0.1:5000/api/products/<product_id>/report \
  -H 'Content-Type: application/json' \
  -d '{"format":"pdf"}'
```

### API surface

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Liveness + OCR / Playwright / NER flags |
| GET | `/api/about` | Service card |
| GET | `/api/stats` | Dashboard aggregates |
| GET | `/api/samples` | Demo sample list |
| GET | `/api/demo/catalog` | DemoMart URLs + regex-blind flags |
| GET | `/api/rules` | Loaded rule set |
| POST | `/api/scan/sample` | `{ "sample_id": "honey_complete" }` |
| POST | `/api/scan/text` | `{ "page_text", "ocr_text?", "name?" }` |
| POST | `/api/scan/url` | `{ "url" }` or pasted `html` |
| POST | `/api/scan/image` | multipart `image` |
| GET | `/api/products` | Scan history |
| GET | `/api/products/:id` | Detail + fields + findings |
| POST | `/api/findings/:id/review` | `confirm` \| `reject` \| `needs_review` |
| POST | `/api/products/:id/review` | Product-level review status |
| POST | `/api/products/:id/report` | `{ "format": "json" \| "pdf" }` |
| GET | `/api/reports/:id` | Fetch stored report / PDF file |

---

## Project structure

```
LEGAL-METROLOGY-PROJECT/
├── backend/
│   ├── app/
│   │   ├── main.py              # Flask app, DemoMart, optional SPA
│   │   ├── config.py            # Env / paths / disclaimer
│   │   ├── routes/api.py        # REST API
│   │   ├── services/            # pipeline, scraper, ocr, rules, storage, reports, samples
│   │   ├── field_extractor/     # regex, NER, merge
│   │   ├── demo_store/          # catalog + HTML storefront + images
│   │   └── ml/                  # optional DistilBERT train/eval
│   ├── data/rules.json          # prototype rule set
│   ├── data/ner_gold/           # NER gold JSONL
│   ├── tests/
│   ├── scripts/verify_demo.py
│   ├── requirements.txt
│   ├── requirements-ml.txt
│   ├── .env.example
│   └── run.py
├── frontend/                    # React + Vite dashboard
├── docs/                        # Architecture + plain-language guides
├── notebooks/train_ner.ipynb
├── .github/workflows/pytest.yml
└── README.md
```

---

## Design principles (coded)

- Never invent field values — missing → `not_detected` with reason  
- Conflicts → `ambiguous` for human review  
- Bare prices ≠ MRP without an MRP-like label  
- Score prioritizes review work; it is not certification  
- Disclaimer on API responses and reports  
- Live scrape is best-effort; demos must not depend on marketplaces  

---

## Environment variables

See [`backend/.env.example`](backend/.env.example). Common keys: `HOST`, `PORT`, `SECRET_KEY`, `DATA_DIR`, `EXTRACTOR_MODE`, optional `RULES_PATH`, `NER_MODEL_DIR`, `PLAYWRIGHT_BROWSERS_PATH`, `FLASK_DEBUG`.

---

## Further reading

| Doc | Contents |
|-----|----------|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Pipeline and module map |
| [docs/01-what-is-this.md](docs/01-what-is-this.md) | Plain-language overview |
| [docs/02-how-the-machine-works.md](docs/02-how-the-machine-works.md) | Processes, ports, on-disk layout |
| [docs/03-regex-and-ai.md](docs/03-regex-and-ai.md) | Regex vs DistilBERT NER vs rules |
| [docs/04-start-by-yourself.md](docs/04-start-by-yourself.md) | Manual start checklist |
| [docs/05-demo-script-and-limits.md](docs/05-demo-script-and-limits.md) | Demo script and honest limits |
| [docs/VIVA_DEMO.md](docs/VIVA_DEMO.md) | Viva-oriented demo path |
| [docs/PROJECT_SPEC.md](docs/PROJECT_SPEC.md) | Canonical project specification |

Built as a Computer Engineering mini-project prototype (SIES GST).
