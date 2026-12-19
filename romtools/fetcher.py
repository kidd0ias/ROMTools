from pathlib import Path
from urllib.parse import urlparse
import zipfile
import requests
from rich.console import Console

console = Console()

def inspect_local_source(path_str: str) -> None:
    target = Path(path_str.strip().strip('"'))
    if not target.exists():
        console.print(f"[red]File not found: {target}[/red]")
        return
    console.print(f"[green]Local file:[/green] {target} ({target.stat().st_size} bytes)")
    if target.suffix == ".zip" and zipfile.is_zipfile(target):
        with zipfile.ZipFile(target, "r") as zf:
            names = zf.namelist()
            console.print(f"Entries: {len(names)}")
            console.print(f"Has payload.bin: {'payload.bin' in names}")

def inspect_remote_source(url: str) -> None:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        console.print("[red]Only http/https URLs are allowed[/red]")
        return
    resp = requests.head(url.strip(), allow_redirects=True, timeout=15)
    accept_ranges = resp.headers.get("Accept-Ranges", "unknown")
    content_len = resp.headers.get("Content-Length", "unknown")
    console.print(f"Status: {resp.status_code} | Size: {content_len} | Ranges: {accept_ranges}")

def run_fetcher() -> None:
    mode = input("Source type (local/url): ").strip().lower()
    if mode == "local":
        path_str = input("Path to .zip or payload.bin: ")
        inspect_local_source(path_str)
    elif mode == "url":
        url = input("ROM recovery ZIP URL: ")
        inspect_remote_source(url)
    else:
        console.print("[yellow]Invalid mode[/yellow]")
