from pathlib import Path
import zipfile
from rich.console import Console
from rich.table import Table
from romtools.payload_parser import parse_manifest_partitions, parse_payload_header
from romtools.remote_zip import RemoteZipReader
from romtools.security import resolve_safe_path
from romtools.storage import ensure_workspace, write_json_report

console = Console()

def _show_partitions(source_label: str, block_size: int, parts: list) -> None:
    table = Table(title=f"payload.bin partitions ({source_label}) | block={block_size}")
    table.add_column("Partition", style="cyan")
    table.add_column("Ops", justify="right")
    table.add_column("Size (MB)", justify="right")
    table.add_column("First Offset", justify="right")
    for p in parts:
        mb = f"{p.total_bytes / (1024 * 1024):.1f}" if p.total_bytes else "-"
        off = str(p.first_data_offset) if p.first_data_offset is not None else "-"
        table.add_row(p.name, str(p.operations), mb, off)
    console.print(table)

def _inspect_local_payload_file(path: Path, payload_offset: int = 0) -> None:
    with open(path, "rb") as f:
        f.seek(payload_offset)
        header = f.read(24)
        version, manifest_len, sig_len = parse_payload_header(header)
        manifest_bytes = f.read(manifest_len)
    block_size, parts = parse_manifest_partitions(manifest_bytes)
    console.print(f"Version: {version} | Manifest: {manifest_len} B | Sig: {sig_len} B")
    _show_partitions(path.name, block_size, parts)
    report = write_json_report(
        "payload_local",
        {
            "file": str(path),
            "version": version,
            "block_size": block_size,
            "partitions": [p.__dict__ for p in parts],
        },
    )
    console.print(f"[green]Saved report:[/green] {report}")

def inspect_local_source(path_str: str) -> None:
    ok, res = resolve_safe_path(path_str, must_exist=True)
    if not ok:
        console.print(f"[red]{res}[/red]")
        return
    target = res
    assert isinstance(target, Path)
    console.print(f"[green]Local file:[/green] {target} ({target.stat().st_size} bytes)")
    if target.name == "payload.bin":
        _inspect_local_payload_file(target, 0)
        return
    if zipfile.is_zipfile(target):
        with zipfile.ZipFile(target, "r") as zf:
            names = zf.namelist()
            console.print(f"ZIP entries: {len(names)} | Has payload.bin: {'payload.bin' in names}")
            if "payload.bin" in names:
                want = input("Extract payload.bin to workspace to inspect? (y/n): ").strip().lower()
                if want == "y":
                    ws = ensure_workspace()
                    out = ws["extracted"] / "payload.bin"
                    with zf.open("payload.bin") as src, open(out, "wb") as dst:
                        while True:
                            chunk = src.read(4 * 1024 * 1024)
                            if not chunk:
                                break
                            dst.write(chunk)
                    _inspect_local_payload_file(out, 0)

def inspect_remote_source(url: str) -> None:
    try:
        reader = RemoteZipReader(url)
    except Exception as exc:
        console.print(f"[red]Remote probe failed: {exc}[/red]")
        return
    console.print(f"Size: {reader.size} bytes | Range requests: supported")
    try:
        entries = reader.list_entries()
    except Exception as exc:
        console.print(f"[yellow]Could not read ZIP central directory: {exc}[/yellow]")
        return
    names = [e.name for e in entries]
    console.print(f"ZIP entries: {len(entries)} | Has payload.bin: {'payload.bin' in names}")
    payload_entry = next((e for e in entries if e.name == "payload.bin"), None)
    if not payload_entry:
        return
    data_off = reader.get_entry_data_offset(payload_entry)
    header = reader.read_range(data_off, 24)
    try:
        version, manifest_len, sig_len = parse_payload_header(header)
    except Exception as exc:
        console.print(f"[yellow]Header parse note: {exc}[/yellow]")
        return
    console.print(f"payload.bin offset: {data_off} | v{version} | manifest: {manifest_len} B")
    if manifest_len > 25 * 1024 * 1024:
        console.print("[yellow]Manifest larger than 25 MB cap; skipping remote parse[/yellow]")
        return
    manifest = reader.read_range(data_off + 24, manifest_len)
    block_size, parts = parse_manifest_partitions(manifest)
    _show_partitions("remote OTA", block_size, parts)
    report = write_json_report(
        "payload_remote",
        {
            "url": url,
            "zip_size": reader.size,
            "payload_offset": data_off,
            "version": version,
            "block_size": block_size,
            "partitions": [p.__dict__ for p in parts],
        },
    )
    console.print(f"[green]Saved report:[/green] {report}")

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
