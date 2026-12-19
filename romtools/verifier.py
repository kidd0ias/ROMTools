import hashlib
from pathlib import Path
from rich.console import Console
from romtools.security import resolve_safe_path
from romtools.storage import write_json_report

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
    path_str = input("File path to hash: ")
    ok, res = resolve_safe_path(path_str, must_exist=True)
    if not ok:
        console.print(f"[red]{res}[/red]")
        return
    path = res
    assert isinstance(path, Path)
    algo = input("Algorithm (sha256/sha1/md5): ").strip().lower() or "sha256"
    if algo not in {"sha256", "sha1", "md5"}:
        console.print("[red]Unsupported algorithm[/red]")
        return
    digest = calc_hash(path, algo)
    console.print(f"{algo.upper()}: {digest}")
    expected = input("Expected hash (optional, press enter to skip): ").strip().lower()
    matched = None
    if expected:
        matched = digest == expected
        console.print("[green]MATCH[/green]" if matched else "[red]MISMATCH[/red]")
    report = write_json_report(
        "hash_verify",
        {
            "file": str(path),
            "size": path.stat().st_size,
            "algo": algo,
            "digest": digest,
            "expected": expected or None,
            "matched": matched,
        },
    )
    console.print(f"[dim]Report: {report}[/dim]")
