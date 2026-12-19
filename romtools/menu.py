from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import typer

app = typer.Typer()
console = Console()

def run_menu() -> None:
    table = Table(title="ROMTools")
    table.add_column("Option", style="cyan")
    table.add_column("Tool", style="white")
    table.add_row("1", "Online & Local payload.bin Fetcher")
    table.add_row("2", "Flash Plan (Device Based)")
    table.add_row("3", "boot / init_boot Patch Helper")
    table.add_row("4", "Archive & ALT-Format Bridge")
    table.add_row("5", "Hash & Signature Verifier")
    console.print(Panel(table, border_style="green"))
    choice = typer.prompt("Pick a tool (1-5 or q)")
    console.print(f"Selected: {choice}")

@app.command()
def start() -> None:
    run_menu()

if __name__ == "__main__":
    app()
