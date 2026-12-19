from dataclasses import dataclass
import struct

@dataclass
class PartitionSummary:
    name: str
    operations: int
    total_bytes: int
    first_data_offset: int | None
    last_data_end: int

def _read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    shift = 0
    val = 0
    while pos < len(buf):
        b = buf[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, pos
        shift += 7
    raise ValueError("truncated varint")

def _iter_fields(buf: bytes):
    pos = 0
    n = len(buf)
    while pos < n:
        tag, pos = _read_varint(buf, pos)
        field_num = tag >> 3
        wire_type = tag & 0x07
        if wire_type == 0:
            val, pos = _read_varint(buf, pos)
            yield field_num, wire_type, val
        elif wire_type == 1:
            if pos + 8 > n:
                break
            val = struct.unpack("<Q", buf[pos : pos + 8])[0]
            pos += 8
            yield field_num, wire_type, val
        elif wire_type == 2:
            length, pos = _read_varint(buf, pos)
            if pos + length > n:
                break
            val = buf[pos : pos + length]
            pos += length
            yield field_num, wire_type, val
        elif wire_type == 5:
            if pos + 4 > n:
                break
            val = struct.unpack("<I", buf[pos : pos + 4])[0]
            pos += 4
            yield field_num, wire_type, val
        else:
            break

def parse_payload_header(header_24: bytes) -> tuple[int, int, int]:
    if len(header_24) < 24 or header_24[:4] != b"CrAU":
        raise ValueError("not a valid payload.bin (missing CrAU magic)")
    version = struct.unpack(">Q", header_24[4:12])[0]
    manifest_len = struct.unpack(">Q", header_24[12:20])[0]
    sig_len = struct.unpack(">I", header_24[20:24])[0]
    return version, manifest_len, sig_len

def _parse_extent(buf: bytes) -> tuple[int, int]:
    start_block = 0
    num_blocks = 0
    for fnum, wtype, val in _iter_fields(buf):
        if fnum == 1 and wtype == 0:
            start_block = val
        elif fnum == 2 and wtype == 0:
            num_blocks = val
    return start_block, num_blocks

def _parse_operation(buf: bytes, block_size: int) -> tuple[int, int]:
    data_offset = None
    data_length = 0
    dst_blocks = 0
    for fnum, wtype, val in _iter_fields(buf):
        if fnum == 4 and wtype == 0:
            data_offset = val
        elif fnum == 5 and wtype == 0:
            data_length = val
        elif fnum == 7 and wtype == 2:
            _, nb = _parse_extent(val)
            dst_blocks += nb
    size = data_length if data_length > 0 else dst_blocks * block_size
    return data_offset if data_offset is not None else -1, size

def _parse_partition(buf: bytes, block_size: int) -> PartitionSummary:
    name = "unknown"
    ops = 0
    total_bytes = 0
    first_off: int | None = None
    last_end = 0
    for fnum, wtype, val in _iter_fields(buf):
        if fnum == 1 and wtype == 2:
            name = val.decode("utf-8", errors="replace")
        elif fnum == 6 and wtype == 2:
            ops += 1
            off, sz = _parse_operation(val, block_size)
            if off >= 0:
                if first_off is None or off < first_off:
                    first_off = off
                end = off + sz
                if end > last_end:
                    last_end = end
        elif fnum == 13 and wtype == 2:
            for pf, pw, pv in _iter_fields(val):
                if pf == 2 and pw == 0:
                    total_bytes = pv
    return PartitionSummary(name, ops, total_bytes, first_off, last_end)

def parse_manifest_partitions(manifest_bytes: bytes) -> tuple[int, list[PartitionSummary]]:
    block_size = 4096
    partitions: list[PartitionSummary] = []
    for fnum, wtype, val in _iter_fields(manifest_bytes):
        if fnum == 3 and wtype == 0:
            block_size = val or 4096
        elif fnum == 13 and wtype == 2:
            partitions.append(_parse_partition(val, block_size))
    return block_size, partitions
