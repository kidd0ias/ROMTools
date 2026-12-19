from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from romtools.archive_bridge import run_archive_bridge
from romtools.fetcher import run_fetcher
from romtools.flash_plan import run_flash_plan
from romtools.patch_helper import run_patch_helper
from romtools.storage import ensure_workspace
from romtools.verifier import run_verifier

console = Console()

def _pause() -> None:
    input("\nPress Enter to return to menu...")

def _show_workspace() -> None:
    ws = ensure_workspace()
    table = Table(title="Workspace Artifacts")
    table.add_column("Folder", style="cyan")
    table.add_column("Files", justify="right")
    for name, folder in ws.items():
        if name == "root":
            continue
        count = sum(1 for p in folder.rglob("*") if p.is_file())
        table.add_row(name, str(count))
    console.print(table)
    console.print(f"[dim]Path: {ws['root']}[/dim]")

def run_menu() -> None:
    ensure_workspace()
    while True:
        table = Table(title="ROMTools v0.2")
        table.add_column("Option", style="cyan")
        table.add_column("Tool", style="white")
        table.add_row("1", "Online & Local payload.bin Fetcher + Parser")
        table.add_row("2", "Flash Plan (Device Based + Saved JSON)")
        table.add_row("3", "boot / init_boot Header & Backup Helper")
        table.add_row("4", "Archive & ALT-Format Bridge (Safe Extract)")
        table.add_row("5", "Hash & Signature Verifier + Report")
        table.add_row("w", "Workspace Summary")
        table.add_row("q", "Quit")
        console.print(Panel(table, border_style="green"))
        choice = input("Pick a tool: ").strip().lower()
        if choice == "1":
            run_fetcher()
            _pause()
        elif choice == "2":
            run_flash_plan()
            _pause()
        elif choice == "3":
            run_patch_helper()
            _pause()
        elif choice == "4":
            run_archive_bridge()
            _pause()
        elif choice == "5":
            run_verifier()
            _pause()
        elif choice == "w":
            _show_workspace()
            _pause()
        elif choice == "q":
            break
        else:
            console.print("[yellow]Invalid choice[/yellow]")
