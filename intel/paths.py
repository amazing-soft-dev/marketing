"""Project path helpers."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTEXT_DIR = ROOT / "context"
EVIDENCE_DIR = ROOT / "evidence"
REPORTS_DIR = ROOT / "reports"
SESSIONS_DIR = ROOT / "sessions"
COMPETITORS_PATH = CONTEXT_DIR / "competitors.json"
