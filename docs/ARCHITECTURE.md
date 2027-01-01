# MetroCheck architecture

Decision-support screening for Indian Legal Metrology–style packaging declarations on e-commerce listings. Automated findings are first-pass only; a human reviewer confirms before any enforcement conclusion.

## Runtime components

| Piece | Role |
|-------|------|
| Flask API (`backend/`) | Orchestrates scrape/OCR → field extraction → rules → SQLite → reports; hosts DemoMart |
| React + Vite UI (`frontend/`) | Dashboard for scans, findings review, rules reference, catalog history |
| DemoMart | Local fake storefront under `/demo/` with 117 product pages for offline demos |
| SQLite | Persists products, fields, findings, reviews, report metadata under `DATA_DIR` |

Default local ports: API `127.0.0.1:5000`, Vite `127.0.0.1:5173` (proxies `/api` to Flask).

## Pipeline

```mermaid
flowchart LR
  subgraph inputs [Inputs]
    URL[Product URL]
    IMG[Packaging image]
    TXT[Pasted text]
    SMP[Demo sample / DemoMart]
  end

  subgraph collect [Collect]
    SCR[Scraper requests / optional Playwright]
    OCR[Optional Tesseract OCR]
  end

  subgraph extract [Extract]
    RX[Regex patterns]
    NER[Optional DistilBERT NER]
    HY[Hybrid merge]
  end

  subgraph decide [Decide]
    RE[Rule engine rules.json]
    RV[Human review API]
    RP[JSON / PDF report]
  end

  URL --> SCR
  SMP --> SCR
  IMG --> OCR
  TXT --> HY
  SCR --> HY
  OCR --> HY
  RX --> HY
  NER --> HY
  HY --> RE
  RE --> RV
  RV --> RP
```

### Extraction modes (`EXTRACTOR_MODE`)

- `regex` — precision-first labeled patterns only (`field_extractor/patterns.py`).
- `ner` — offline DistilBERT token classifier when weights exist under `app/ml/ner_model/`.
- `hybrid` (default) — regex first; NER fills misses; conflicts become `ambiguous`. Regex is never replaced.

Weights (`model.safetensors`) are gitignored (~250 MB). Without them, health reports `ner_available: false` and hybrid falls back to regex.

### Fields checked

`product_name`, `mrp`, `net_quantity`, `manufacturer`, `country_of_origin`, `manufacturing_date`, `expiry_date`.

### Rule engine

Configurable JSON in `backend/data/rules.json` (prototype set: presence, any-of, confidence, ambiguous). Score is prioritization only, not certification. Every API/report payload includes the system disclaimer from `app.config.SYSTEM_DISCLAIMER`.

## Key modules

```
backend/app/
  main.py                 Flask app, DemoMart routes, optional SPA from frontend/dist
  routes/api.py           REST surface under /api
  services/pipeline.py    End-to-end scan orchestration
  services/scraper.py     URL / HTML collect (requests + optional Playwright)
  services/ocr_service.py Tesseract bridge (optional)
  services/rules.py       Rule evaluation
  services/storage.py     SQLite persistence
  services/reports.py     JSON + ReportLab PDF
  services/samples.py     Built-in sample payloads + DemoMart-backed samples
  field_extractor/        Regex, NER, merge, normalize
  demo_store/             Catalog, render, static images
  ml/                     Dataset build, train, eval (optional)
```

## Design constraints (as coded)

- Missing fields stay `not_detected` with a reason — no invented values.
- Conflicting sources → `ambiguous` for human review.
- Bare prices are not treated as MRP without an MRP-like label.
- Live marketplace scrape is best-effort; demos use DemoMart / samples when sites return bot walls (`marketplace_blocked`).
