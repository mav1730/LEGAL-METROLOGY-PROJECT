from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]


def _windows_dev_root() -> Path | None:
    """Optional developer layout on Windows only (``D:\\legal-metrology``).

    Raw ``D:\\...`` strings are a single relative filename on POSIX and must
    never be mkdir'd (they pollute the clone as ``D:\\legal-metrology\\data``).
    """
    if sys.platform != "win32":
        return None
    root = Path("D:/legal-metrology")
    return root if root.is_dir() else None


_WIN_DEV = _windows_dev_root()

# Optional local Playwright browser cache (developer machine only)
if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ and _WIN_DEV is not None:
    _browser_dir = _WIN_DEV / "browsers"
    if _browser_dir.is_dir():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(_browser_dir)

# Runtime data (DB, uploads, reports)
if os.getenv("DATA_DIR"):
    DATA_DIR = Path(os.getenv("DATA_DIR")).resolve()
elif _WIN_DEV is not None:
    DATA_DIR = _WIN_DEV / "data"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
else:
    DATA_DIR = (BASE_DIR / "data").resolve()

UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLES_DIR = DATA_DIR / "samples"
DB_PATH = DATA_DIR / "compliance.db"
# Rules stay with the app package (small file)
RULES_PATH = Path(os.getenv("RULES_PATH", BASE_DIR / "data" / "rules.json")).resolve()

HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "5000"))
SECRET_KEY = os.getenv("SECRET_KEY", "dev-legal-metrology-key")
DEMO_MODE = os.getenv("DEMO_MODE", "1") not in ("0", "false", "False")
PLAYWRIGHT_BROWSERS_PATH = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "")

# Field extractor: regex (precision-first) | ner (offline DistilBERT) | hybrid
_EXTRACTOR_MODE_RAW = os.getenv("EXTRACTOR_MODE", "hybrid").strip().lower()
EXTRACTOR_MODE = (
    _EXTRACTOR_MODE_RAW
    if _EXTRACTOR_MODE_RAW in {"regex", "ner", "hybrid"}
    else "hybrid"
)
NER_MODEL_DIR = Path(
    os.getenv("NER_MODEL_DIR", BASE_DIR / "app" / "ml" / "ner_model")
).resolve()

SYSTEM_DISCLAIMER = (
    "This system is a compliance-screening and decision-support tool. "
    "Automated findings are potential issues only and are not a final legal "
    "determination. A human reviewer must confirm before any enforcement action."
)


def local_base() -> str:
    """Address this process can use to fetch its own DemoMart pages."""
    host = "127.0.0.1" if HOST in {"0.0.0.0", "::"} else HOST
    return f"http://{host}:{PORT}"


def public_base() -> str:
    """Origin the visitor used. Falls back to this machine when there is no request."""
    try:
        from flask import has_request_context, request

        if has_request_context():
            return request.url_root.rstrip("/")
    except Exception:
        pass
    return local_base()


def dashboard_href() -> str:
    """Live Vite app on this machine. Any other host gets the same-origin dashboard."""
    try:
        from flask import has_request_context, request

        if has_request_context():
            host = (request.host or "").split(":")[0].strip().lower()
            if host and host not in {"127.0.0.1", "localhost"}:
                return "/"
    except Exception:
        pass
    return "http://127.0.0.1:5173/"


def ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
