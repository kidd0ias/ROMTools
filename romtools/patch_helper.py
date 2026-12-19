from pathlib import Path
import shutil
from rich.console import Console

console = Console()

def run_patch_helper() -> None:
    src_str = input("Path to boot.img or init_boot.img: ").strip().strip('"')
    src = Path(src_str)
    if not src.exists():
        console.print(f"[red]Image not found: {src}[/red]")
        return
    out_dir = Path("romtools_workspace") / "patched"
    out_dir.mkdir(parents=True, exist_ok=True)
    backup = out_dir / f"{src.stem}_stock{src.suffix}"
    shutil.copy2(src, backup)
    with open(src, "rb") as f:
        magic = f.read(8)
    console.print(f"Saved stock backup: {backup}")
    console.print(f"Header bytes: {magic}")
    console.print("Next: patch this image in your root manager app and re-verify hash")
