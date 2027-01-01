# How to start everything without an AI

Print this. Follow in order. Do not skip the health check.

## You need

- A clone of this repository
- Python 3.11+ and Node.js 18+
- Optional: DistilBERT weights under `backend/app/ml/ner_model/model.safetensors` for NER (regex + DemoMart work without them)

## Fastest path on Windows

1. Open the project folder in Explorer.
2. Create a backend venv once (PowerShell):

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
```

3. Right-click `START-EVERYTHING.ps1` → **Run with PowerShell**.  
   (If Windows blocks it: “Open PowerShell here” and type `.\START-EVERYTHING.ps1`)
4. Two extra windows open (backend, frontend). **Do not close them.**
5. Wait until the first window prints `API is up`.
6. Browser:
   - Dashboard: http://127.0.0.1:5173/
   - Fake shop: http://127.0.0.1:5000/demo/
   - Health: http://127.0.0.1:5000/api/health

Hard-refresh the dashboard (Ctrl+F5) if you still see an old layout.

## Manual path

### A. Backend

```powershell
.\start-backend.ps1
```

Or:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python run.py
```

Wait until you see `Running on http://127.0.0.1:5000`.

Open http://127.0.0.1:5000/api/health

Must show:

- `"ok": true`
- `"extractor_mode": "hybrid"` (unless you changed `EXTRACTOR_MODE`)
- `"ner_available": true` only if weights + ML deps are installed; `false` is normal on a fresh clone

### B. Frontend (second window)

```powershell
.\start-frontend.ps1
```

First time it may run `npm install`. Then:

```
Local: http://127.0.0.1:5173/
```

**Prefer 5173.** 5174 is only a fallback when 5173 is already taken.

### C. First proof scans

1. DemoMart → **HIVE honey** → copy the URL → dashboard scanner → paste → Scan.  
   Score should be high. Fields found with normal labels (`MRP`, `Manufactured by`).
2. DemoMart → **Golden Grain Atta** (`.../demo/dp/golden-grain-atta-5kg`) → Scan.  
   Page uses paraphrased labels (`Stated consumer price` / `Plant operator`). Regex alone misses; hybrid fills when NER is loaded (`source` can show `ner`).
3. Optional: a real Amazon URL. If you get “Marketplace blocked automated access”, that is correct. Paste product details or stay on DemoMart.

## If something is red

| Symptom | Likely cause | Fix |
|---|---|---|
| Health page will not load | Backend window closed or crashed | Start `start-backend.ps1` again |
| `ner_available: false` | No local weights / no torch | Expected on a fresh clone; install `requirements-ml.txt` and train or copy weights |
| Dashboard blank / old UI | Wrong port or cached JS | Use **5173**, Ctrl+F5 |
| `ECONNREFUSED 5000` in frontend | API not up yet | Wait for health, then refresh |
| Port already in use | Old Python/Node still running | Close those windows, or end `python` / `node` |
| Image scan fails | Tesseract not installed | Use paste-text or DemoMart; OCR is optional |
| Amazon CAPTCHA | Their bot wall | Paste HTML/text or DemoMart. Do not “bypass.” |

## Tests (optional)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip install pytest
cd ..
python -m pytest backend/tests -q
```

These tests do **not** need the NER model. A fresh GitHub clone has no DistilBERT weights, so `ner_available` is false until you train or copy `backend/app/ml/ner_model/model.safetensors`. Regex and DemoMart still run.

## Stop

Close the two PowerShell windows. That stops the site.

## Retrain NER (only if weights are missing)

From `backend/` with ML extras installed:

```powershell
python -m app.ml.make_dataset
python -m app.ml.train_ner
```

CPU is slow (tens of minutes). Colab T4 is faster. See README “Optional: NER weights”.

Next: [05-demo-script-and-limits.md](05-demo-script-and-limits.md)
