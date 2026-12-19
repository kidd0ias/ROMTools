from dataclasses import dataclass
import struct
import requests
from romtools.security import is_safe_url

EOCD_SIG = b"PK\x05\x06"
CEN_SIG = b"PK\x01\x02"
ZIP64_EOCD_LOC_SIG = b"PK\x06\x07"
ZIP64_EOCD_SIG = b"PK\x06\x06"

@dataclass
class ZipEntryInfo:
    name: str
    offset: int
    compressed_size: int
    uncompressed_size: int
    method: int

class RemoteZipReader:
    def __init__(self, url: str, timeout: int = 30) -> None:
        ok, reason = is_safe_url(url)
        if not ok:
            raise ValueError(reason)
        self.url = url.strip()
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "ROMTools/0.2"})
        self.size = self._probe_size_and_ranges()

    def _probe_size_and_ranges(self) -> int:
        head = self.session.head(self.url, allow_redirects=True, timeout=self.timeout)
        head.raise_for_status()
        ranges = head.headers.get("Accept-Ranges", "").lower()
        content_len = head.headers.get("Content-Length")
        if content_len and content_len.isdigit():
            total = int(content_len)
        else:
            probe = self.session.get(self.url, headers={"Range": "bytes=0-0"}, timeout=self.timeout)
            cr = probe.headers.get("Content-Range", "")
            if "/" not in cr:
                raise RuntimeError("remote server did not return file size")
            total = int(cr.split("/")[-1])
        if "bytes" not in ranges:
            test = self.session.get(self.url, headers={"Range": "bytes=0-15"}, timeout=self.timeout)
            if test.status_code != 206:
                raise RuntimeError("remote server does not support HTTP Range requests")
        return total

    def read_range(self, start: int, length: int) -> bytes:
        end = min(self.size - 1, start + length - 1)
        resp = self.session.get(
            self.url,
            headers={"Range": f"bytes={start}-{end}"},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.content

    def _find_eocd(self) -> tuple[int, int, int]:
        tail_len = min(self.size, 65557)
        tail = self.read_range(self.size - tail_len, tail_len)
        idx = tail.rfind(EOCD_SIG)
        if idx == -1:
            raise RuntimeError("ZIP EOCD signature not found")
        eocd = tail[idx : idx + 22]
        _, _, _, _, total_entries, cd_size, cd_offset, _ = struct.unpack("<4sHHHHIIH", eocd)
        base_pos = self.size - tail_len + idx
        if base_pos >= 20:
            loc_start = max(0, idx - 20)
            loc_pos = tail.rfind(ZIP64_EOCD_LOC_SIG, loc_start, idx)
            if loc_pos != -1:
                _, zip64_eocd_offset, _ = struct.unpack("<4sQI", tail[loc_pos : loc_pos + 20])
                z64 = self.read_range(zip64_eocd_offset, 56)
                if z64[:4] == ZIP64_EOCD_SIG:
                    _, _, _, _, _, total_entries_64, cd_size_64, cd_offset_64 = struct.unpack(
                        "<4sQHHIIQQQ", z64
                    )
                    return int(total_entries_64), int(cd_size_64), int(cd_offset_64)
        return total_entries, cd_size, cd_offset

    def list_entries(self) -> list[ZipEntryInfo]:
        _, cd_size, cd_offset = self._find_eocd()
        cd_data = self.read_range(cd_offset, cd_size)
        entries: list[ZipEntryInfo] = []
        pos = 0
        while pos + 46 <= len(cd_data):
            if cd_data[pos : pos + 4] != CEN_SIG:
                break
            (
                _, _, _, _, method, _, _, crc, comp_sz, uncomp_sz,
                name_len, extra_len, comment_len, _, _, _, local_off,
            ) = struct.unpack("<4sHHHHHHIIIHHHHHII", cd_data[pos : pos + 46])
            name_bytes = cd_data[pos + 46 : pos + 46 + name_len]
            name = name_bytes.decode("utf-8", errors="replace")
            extra = cd_data[pos + 46 + name_len : pos + 46 + name_len + extra_len]
            off = local_off
            u_sz = uncomp_sz
            c_sz = comp_sz
            e_pos = 0
            while e_pos + 4 <= len(extra):
                hdr_id, data_sz = struct.unpack("<HH", extra[e_pos : e_pos + 4])
                body = extra[e_pos + 4 : e_pos + 4 + data_sz]
                if hdr_id == 0x0001:
                    vals = []
                    for i in range(0, len(body), 8):
                        if i + 8 <= len(body):
                            vals.append(struct.unpack("<Q", body[i : i + 8])[0])
                    idx_v = 0
                    if uncomp_sz == 0xFFFFFFFF and idx_v < len(vals):
                        u_sz = vals[idx_v]; idx_v += 1
                    if comp_sz == 0xFFFFFFFF and idx_v < len(vals):
                        c_sz = vals[idx_v]; idx_v += 1
                    if local_off == 0xFFFFFFFF and idx_v < len(vals):
                        off = vals[idx_v]; idx_v += 1
                e_pos += 4 + data_sz
            entries.append(ZipEntryInfo(name, off, c_sz, u_sz, method))
            pos += 46 + name_len + extra_len + comment_len
        return entries

    def find_entry(self, entry_name: str) -> ZipEntryInfo | None:
        for e in self.list_entries():
            if e.name == entry_name:
                return e
        return None

    def get_entry_data_offset(self, entry: ZipEntryInfo) -> int:
        header = self.read_range(entry.offset, 30)
        if header[:4] != b"PK\x03\x04":
            raise RuntimeError("invalid local ZIP header")
        name_len, extra_len = struct.unpack("<HH", header[26:30])
        return entry.offset + 30 + name_len + extra_len
