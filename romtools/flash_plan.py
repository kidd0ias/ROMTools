import json
from rich.console import Console
from rich.table import Table
from romtools.storage import ensure_workspace

console = Console()

DEVICE_NOTES = {
    "cubs": "Pixel / AOSP target; confirm active slot and vbmeta flags before flashing",
    "marble": "Xiaomi Poco F5; check MIUI/HyperOS fastbootd slot state",
    "felix": "Pixel Fold; verify bootloader unlock state before touching partitions",
}

def run_flash_plan() -> None:
    device = input("Device codename: ").strip().lower() or "unknown"
    slot = input("Active slot (a/b/none): ").strip().lower() or "a"
    other_slot = "b" if slot == "a" else ("a" if slot == "b" else slot)
    bootloader = input("Bootloader unlocked? (y/n): ").strip().lower() or "y"
    parts_raw = input("Partitions to include (comma sep, default init_boot,boot,vbmeta): ").strip()
    parts = [x.strip() for x in (parts_raw or "init_boot,boot,vbmeta").split(",") if x.strip()]

    steps: list[tuple[str, str]] = [
        ("1", "Verify SHA256 hashes of all target images before flashing"),
        ("2", "Back up userdata and critical partitions"),
    ]
    if bootloader != "y":
        steps.append(("3", "fastboot flashing unlock  (WARNING: wipes device)"))
    else:
        steps.append(("3", "adb reboot bootloader"))
        if slot in {"a", "b"}:
            steps.append(("4", f"fastboot --set-active={slot}"))
        for p in parts:
            if p == "vbmeta":
                steps.append((str(len(steps) + 1), "fastboot flash --disable-verity --disable-verification vbmeta vbmeta.img"))
            else:
                target = f"{p}_{slot}" if slot in {"a", "b"} else p
                steps.append((str(len(steps) + 1), f"fastboot flash {target} {p}.img"))
        steps.append((str(len(steps) + 1), f"Confirm inactive slot ({other_slot}) is untouched, then fastboot reboot"))

    table = Table(title=f"Flash Plan - {device} (slot {slot})")
    table.add_column("Step", style="cyan")
    table.add_column("Command / Action", style="white")
    for s, cmd in steps:
        table.add_row(s, cmd)
    console.print(table)
    if device in DEVICE_NOTES:
        console.print(f"[dim]Note: {DEVICE_NOTES[device]}[/dim]")

    ws = ensure_workspace()
    out = ws["plans"] / f"{device}_slot_{slot}.json"
    out.write_text(
        json.dumps({"device": device, "slot": slot, "steps": steps}, indent=2),
        encoding="utf-8",
    )
    console.print(f"[green]Saved plan:[/green] {out}")
