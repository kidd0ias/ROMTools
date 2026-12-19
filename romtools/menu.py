from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import typer
from romtools.archive_bridge import run_archive_bridge
from romtools.fetcher import run_fetcher
from romtools.flash_plan import run_flash_plan
from romtools.patch_helper import run_patch_helper
from romtools.verifier import run_verifier

app = typer.Typer()
console = Console()

def run_menu() -> None:
    while True:
        table = Table(title="ROMTools")
        table.add_column("Option", style="cyan")
        table.add_column("Tool", style="white")
        table.add_row("1", "Online & Local payload.bin Fetcher")
        table.add_row("2", "Flash Plan (Device Based)")
        table.add_row("3", "boot / init_boot Patch Helper")
        table.add_row("4", "Archive & ALT-Format Bridge")
        table.add_row("5", "Hash & Signature Verifier")
        table.add_row("q", "Quit")
        console.print(Panel(table, border_style="green"))
        choice = input("Pick a tool: ").strip().lower()
        if choice == "1":
            run_fetcher()
        elif choice == "2":
            run_flash_plan()
        elif choice == "3":
            run_patch_helper()
        elif choice == "4":
            run_archive_bridge()
        elif choice == "5":
            run_verifier()
        elif choice == "q":
            break
        else:
            console.print("[yellow]Invalid choice[/yellow]")

@app.command()
def start() -> None:
    run_menu()

if __name__ == "__main__":
    app()
