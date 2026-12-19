from pathlib import Path
import tarfile
import zipfile
from rich.console import Console

console = Console()

def run_archive_bridge() -> None:
    path_str = input("Path to archive (.zip, .tar, .tar.md5, .lz4, .img): ").strip().strip('"')
    path = Path(path_str)
    if not path.exists():
        console.print(f"[red]File not found: {path}[/red]")
        return
    name = path.name.lower()
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path, "r") as zf:
            items = zf.namelist()[:15]
            console.print(f"ZIP entries ({len(zf.namelist())} total): {items}")
    elif name.endswith((".tar", ".tar.gz", ".tar.xz", ".tar.md5")):
        with tarfile.open(path, "r:*") as tf:
            members = [m.name for m in tf.getmembers()[:15]]
            console.print(f"TAR entries ({len(tf.getmembers())} total): {members}")
    elif name.endswith(".lz4"):
        console.print("LZ4 container detected; decompress with lz4 CLI or python lz4 binding")
    else:
        console.print(f"Raw/other format: {path.suffix or 'none'} ({path.stat().st_size} bytes)")
