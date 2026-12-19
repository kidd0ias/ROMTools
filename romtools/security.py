from pathlib import Path
from urllib.parse import urlparse
import ipaddress

BLOCKED_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}

def is_safe_url(url: str) -> tuple[bool, str]:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        return False, "only http and https urls are allowed"
    host = (parsed.hostname or "").lower()
    if not host or host in BLOCKED_HOSTS:
        return False, "blocked host"
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False, "private or local ip blocked"
    except ValueError:
        pass
    return True, "ok"

def resolve_safe_path(path_str: str, must_exist: bool = True) -> tuple[bool, Path | str]:
    cleaned = path_str.strip().strip('"').strip("'")
    if not cleaned:
        return False, "empty path"
    p = Path(cleaned).expanduser()
    if must_exist:
        if not p.exists():
            return False, f"path not found: {p}"
        if p.is_symlink() and not p.resolve().exists():
            return False, f"broken symlink: {p}"
    return True, p.resolve() if p.exists() else p

def safe_child_path(base_dir: Path, member_name: str) -> Path:
    normalized = member_name.replace("\\", "/").lstrip("/")
    target = (base_dir / normalized).resolve()
    base_resolved = base_dir.resolve()
    if base_resolved not in target.parents and target != base_resolved:
        raise ValueError(f"path traversal blocked: {member_name}")
    return target
