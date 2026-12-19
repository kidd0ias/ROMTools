from pathlib import Path
import hashlib
import json
import shutil
from rich.console import Console
from romtools.security import resolve_safe_path
from romtools.storage import ensure_workspace

console = Console()

def _detect_boot_format(header: bytes) -> str:
    if header.startswith(b"ANDROID!"):
        version = header[8:12]
        return f"Android Boot Image (header={version!r})"
    if header.startswith(b"VNDRBOOT"):
        return "Android Vendor Boot Image"
    if header.startswith(b"CHROMEOS"):
        return "ChromeOS signed kernel blob"
    return "Unknown / raw or patched header"

def run_patch_helper() -> None:
    src_str = input("Path to boot.img or init_boot.img: ")
    ok, res = resolve_safe_path(src_str, must_exist=True)
    if not ok:
        console.print(f"[red]{res}[/red]")
        return
    src = res
    assert isinstance(src, Path)
    with open(src, "rb") as f:
        header = f.read(32)
    fmt = _detect_boot_format(header)
    digest = hashlib.sha256(src.read_bytes()).hexdigest()

    ws = ensure_workspace()
    backup = ws["patched"] / f"{src.stem}_stock{src.suffix}"
    shutil.copy2(src, backup)
    meta = {
        "source": str(src),
        "stock_backup": str(backup),
        "size": src.stat().st_size,
        "format": fmt,
        "sha256": digest,
    }
    meta_path = ws["patched"] / f"{src.stem}_manifest.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    console.print(f"Format: {fmt}")
    console.print(f"SHA256: {digest}")
    console.print(f"[green]Stock backup saved:[/green] {backup}")
    console.print(f"[green]Manifest saved:[/green] {meta_path}")
