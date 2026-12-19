import hashlib
from pathlib import Path
from rich.console import Console

console = Console()

def calc_hash(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def run_verifier() -> None:
    path_str = input("File path to hash: ").strip().strip('"')
    path = Path(path_str)
    if not path.exists():
        console.print(f"[red]File not found: {path}[/red]")
        return
    algo = input("Algorithm (sha256/md5): ").strip().lower() or "sha256"
    if algo not in {"sha256", "md5", "sha1"}:
        console.print("[red]Unsupported algorithm[/red]")
        return
    digest = calc_hash(path, algo)
    console.print(f"{algo.upper()}: {digest}")
    expected = input("Expected hash (optional, press enter to skip): ").strip().lower()
    if expected:
        if digest == expected:
            console.print("[green]MATCH[/green]")
        else:
            console.print("[red]MISMATCH[/red]")
