# ROMTools

A lightweight terminal toolbox for inspecting, verifying, and organizing Android ROM files—built to run cleanly on **Windows**, **macOS**, **Linux**, and **Termux (Android)**.

## Features

1. **Online & Local `payload.bin` Fetcher** — Inspect remote ROM recovery ZIP URLs (range support, size) or local `.zip` / `payload.bin` files.
2. **Flash Plan (Device Based)** — Generates a step-by-step, slot-aware flashing checklist for your device codename.
3. **`boot` / `init_boot` Patch Helper** — Backs up your stock image into `romtools_workspace/patched/` and inspects header bytes before rooting/patching.
4. **Archive & ALT-Format Bridge** — Peeks inside `.zip`, `.tar`, `.tar.gz`, `.tar.xz`, `.tar.md5`, `.lz4`, and raw `.img` files.
5. **Hash & Signature Verifier** — Computes `SHA256`, `MD5`, or `SHA1` hashes and compares them against an expected checksum.

---

## Quick Start (Desktop: Windows / macOS / Linux)

```bash
git clone https://github.com/YOUR_USERNAME/ROMTools.git
cd ROMTools
pip install -r requirements.txt
python romtools.py
```

*(Replace `YOUR_USERNAME` with your GitHub username.)*

---

## Quick Start (Termux / Mobile Terminal)

`ROMTools` works directly in **Termux** on Android with zero root required.

### 1. Install packages
```bash
pkg update && pkg upgrade -y
pkg install python git -y
```

### 2. Grant storage access (so you can inspect downloaded ROMs)
```bash
termux-setup-storage
```
Your phone's internal storage will appear at `~/storage/shared/` (for example, `~/storage/shared/Download/`).

### 3. Clone & run
```bash
git clone https://github.com/YOUR_USERNAME/ROMTools.git
cd ROMTools
pip install -r requirements.txt
python romtools.py
```

### Termux tips
- **Finding your ROM file:** When `ROMTools` asks for a file path, use `/sdcard/Download/your_rom.zip` or `~/storage/shared/Download/your_rom.zip`.
- **Small screen layout:** Use landscape mode or pinch-to-zoom out slightly if the terminal table wraps weirdly.
- **No external binaries required:** Everything runs in pure Python so `pip install -r requirements.txt` stays fast on mobile.

---

## Project Structure

```text
ROMTools/
  requirements.txt
  romtools.py
  README.md
  romtools/
    __init__.py
    menu.py
    fetcher.py
    flash_plan.py
    patch_helper.py
    archive_bridge.py
    verifier.py
```

## Notes
- Always verify hashes before flashing any `boot.img`, `init_boot.img`, or `vbmeta.img`.
- `ROMTools` keeps your stock images untouched and stores backups inside `romtools_workspace/`.
