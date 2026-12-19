from pathlib import Path
import hashlib
import shutil
import tarfile
import zipfile
from rich.console import Console
from romtools.security import resolve_safe_path, safe_child_path
from romtools.storage import ensure_workspace

console = Console()

def _verify_tar_md5(path: Path) -> bool:
    raw = path.read_bytes()
    marker = raw.rfind(b"MD5")
    if marker == -1:
        return False
    tail_text = raw[marker:].decode("latin1", errors="ignore")
    parts = tail_text.replace("=", " ").split()
    expected = next((p.lower() for p in parts if len(p) == 32 and all(c in "0123456789abcdefABCDEF" for c in p)), None)
    if not expected:
        return False
    actual = hashlib.md5(raw[:marker]).hexdigest()
    return actual == expected

def run_archive_bridge() -> None:
    path_str = input("Path to archive (.zip, .tar, .tar.md5, .lz4, .img): ")
    ok, res = resolve_safe_path(path_str, must_exist=True)
    if not ok:
        console.print(f"[red]{res}[/red]")
        return
    path = res
    assert isinstance(path, Path)
    name = path.name.lower()
    ws = ensure_workspace()
    out_dir = ws["extracted"] / path.stem

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path, "r") as zf:
            members = zf.namelist()
            console.print(f"ZIP entries ({len(members)}): {members[:10]}")
            if input("Extract all safely? (y/n): ").strip().lower() == "y":
                out_dir.mkdir(parents=True, exist_ok=True)
                for m in members:
                    dest = safe_child_path(out_dir, m)
                    if m.endswith("/"):
                        dest.mkdir(parents=True, exist_ok=True)
                    else:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        with zf.open(m) as src, open(dest, "wb") as dst:
                            shutil.copyfileobj(src, dst)
                console.print(f"[green]Extracted to:[/green] {out_dir}")
    elif name.endswith((".tar", ".tar.gz", ".tar.xz", ".tar.md5")):
        if name.endswith(".tar.md5"):
            ok_md5 = _verify_tar_md5(path)
            console.print(f"tar.md5 footer check: {'PASS' if ok_md5 else 'NOT FOUND / MISMATCH'}")
        with tarfile.open(path, "r:*") as tf:
            members = tf.getmembers()
            console.print(f"TAR entries ({len(members)}): {[m.name for m in members[:10]]}")
            if input("Extract all safely? (y/n): ").strip().lower() == "y":
                out_dir.mkdir(parents=True, exist_ok=True)
                for m in members:
                    dest = safe_child_path(out_dir, m.name)
                    if m.isdir():
                        dest.mkdir(parents=True, exist_ok=True)
                    elif m.isfile():
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        src = tf.extractfile(m)
                        if src:
                            with src, open(dest, "wb") as dst:
                                shutil.copyfileobj(src, dst)
                console.print(f"[green]Extracted to:[/green] {out_dir}")
    elif name.endswith(".lz4"):
        magic = path.read_bytes()[:4]
        console.print(f"LZ4 magic: {magic!r}")
        if shutil.which("lz4") and input("Decompress with lz4 CLI? (y/n): ").strip().lower() == "y":
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / path.stem
            rc = shutil.os.system(f'lz4 -df "{path}" "{out_file}"')
            console.print(f"lz4 exit: {rc} -> {out_file}")
    else:
        console.print(f"Raw/other format: {path.suffix or 'none'} ({path.stat().st_size} bytes)")
