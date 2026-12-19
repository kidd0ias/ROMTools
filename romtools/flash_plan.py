from rich.console import Console
from rich.table import Table

console = Console()

def run_flash_plan() -> None:
    device = input("Device codename (e.g. marble, felix): ").strip() or "unknown"
    slot = input("Active slot (a/b/none): ").strip().lower() or "a"
    bootloader = input("Bootloader unlocked? (y/n): ").strip().lower() or "y"

    table = Table(title=f"Flash Plan - {device}")
    table.add_column("Step", style="cyan")
    table.add_column("Action", style="white")
    table.add_row("1", "Back up userdata and verify SHA256 before flashing")
    table.add_row("2", "Reboot to bootloader / fastbootd")
    if bootloader != "y":
        table.add_row("3", "Unlock bootloader first (will wipe device)")
    else:
        table.add_row("3", f"Confirm target slot ({slot}) and flash init_boot / boot")
    table.add_row("4", "Flash vbmeta with expected flags if modifying partitions")
    table.add_row("5", "Reboot system and verify boot loop status")
    console.print(table)
