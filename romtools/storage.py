from datetime import datetime, timezone
from pathlib import Path
import json

ROOT_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_DIR = ROOT_DIR / "romtools_workspace"

def ensure_workspace() -> dict[str, Path]:
    dirs = {
        "root": WORKSPACE_DIR,
        "downloads": WORKSPACE_DIR / "downloads",
        "extracted": WORKSPACE_DIR / "extracted",
        "patched": WORKSPACE_DIR / "patched",
        "plans": WORKSPACE_DIR / "plans",
        "reports": WORKSPACE_DIR / "reports",
    }
    for p in dirs.values():
        p.mkdir(parents=True, exist_ok=True)
    return dirs

def write_json_report(name: str, payload: dict) -> Path:
    ws = ensure_workspace()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ws["reports"] / f"{name}_{stamp}.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out
