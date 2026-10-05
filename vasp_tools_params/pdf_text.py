#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pdf_text.py —— 只用标准库的 PDF 文本提取器
==========================================

用途：把 LOBSTER 的官方 PDF（用户手册 / FAQ / CHANGELOG / 论文）抽成文本，
供 ``fetch_lobster.py`` 整理成参数与文件说明文档。

支持范围（够用即可，不做通用 PDF 库）：
* 经典 xref 表 + 交叉引用流（``/XRefStm``）；
* 压缩对象流（``/ObjStm``，PDF 1.5+）；
* ``/FlateDecode`` 内容流；
* 简单字体（``/WinAnsiEncoding`` / ``/MacRomanEncoding`` / ``/Differences``）
  与 ``/Type0`` + ``/Identity-H`` 的双字节 CID 文本；
* ``/ToUnicode`` CMap（有的话优先用）。

输出：``pages: list[str]``，按页给出文本。
"""

from __future__ import annotations

import re
import sys
import zlib

# --------------------------------------------------------------------------- #
# 基础解析
# --------------------------------------------------------------------------- #

WHITE = b"\x00\t\n\x0c\r "


class PdfError(RuntimeError):
    pass


def _decompress(data: bytes) -> bytes:
    try:
        return zlib.decompress(data)
    except zlib.error:
        try:
            return zlib.decompressobj().decompress(data)
        except zlib.error:
            return b""


def load_objects(raw: bytes) -> dict[int, bytes]:
    """把 PDF 里所有对象（含对象流内的）读成 {objnum: 原始字节}。"""
    objects: dict[int, bytes] = {}

    # 1) 直接扫描 "N G obj ... endobj"
    for m in re.finditer(rb"(?<![0-9])(\d+)\s+(\d+)\s+obj\b", raw):
        num = int(m.group(1))
        end = raw.find(b"endobj", m.end())
        objects[num] = raw[m.end(): end if end != -1 else len(raw)]

    # 2) 展开对象流
    for num, body in list(objects.items()):
        if b"/ObjStm" not in body:
            continue
        sm = re.search(rb"stream\r?\n", body)
        if not sm:
            continue
        data = body[sm.end():]
        data = data.rsplit(b"endstream", 1)[0]
        data = _decompress(data.strip(b"\r\n"))
        if not data:
            continue
        n_m = re.search(rb"/N\s+(\d+)", body)
        first_m = re.search(rb"/First\s+(\d+)", body)
        if not (n_m and first_m):
            continue
        n, first = int(n_m.group(1)), int(first_m.group(1))
        header = data[:first].split()
        try:
            pairs = [(int(header[2 * i]), int(header[2 * i + 1])) for i in range(n)]
        except (IndexError, ValueError):
            continue
        for i, (objnum, offset) in enumerate(pairs):
            start = first + offset
            end = first + pairs[i + 1][1] if i + 1 < len(pairs) else len(data)
            objects.setdefault(objnum, data[start:end])
    return objects


def stream_bytes(body: bytes) -> bytes:
    """取出对象里的流数据并解压（仅 FlateDecode）。"""
    m = re.search(rb"stream\r?\n", body)
    if not m:
        return b""
    data = body[m.end():]
    data = data.rsplit(b"endstream", 1)[0]
    if b"/FlateDecode" in body[: m.start()]:
        return _decompress(data.rstrip(b"\r\n"))
    return data


def deref(token: bytes, objects: dict[int, bytes]) -> bytes:
    m = re.match(rb"(\d+)\s+\d+\s+R", token.strip())
    if m:
        return objects.get(int(m.group(1)), b"")
    return token


# --------------------------------------------------------------------------- #
# 字体与编码
# --------------------------------------------------------------------------- #

# 常见 LaTeX/Word 字体的符号补充（简单字体里偶发）
EXTRA_MAP = {
    0x0C: "fi", 0x0D: "fl", 0x0E: "ff", 0x0F: "ffi", 0x10: "ffl",
    0x92: "'", 0x93: '"', 0x94: '"', 0x96: "-", 0x97: "-",
    0xA0: " ", 0xB7: "\u00b7", 0xD7: "\u00d7", 0xF7: "\u00f7",
}

WINANSI_HIGH = {
    0x80: "\u20ac", 0x82: "\u201a", 0x83: "\u0192", 0x84: "\u201e", 0x85: "\u2026",
    0x86: "\u2020", 0x87: "\u2021", 0x88: "\u02c6", 0x89: "\u2030", 0x8a: "\u0160",
    0x8b: "\u2039", 0x8c: "\u0152", 0x8e: "\u017d", 0x91: "\u2018", 0x92: "\u2019",
    0x93: "\u201c", 0x94: "\u201d", 0x95: "\u2022", 0x96: "\u2013", 0x97: "\u2014",
    0x98: "\u02dc", 0x99: "\u2122", 0x9a: "\u0161", 0x9b: "\u203a", 0x9c: "\u0153",
    0x9e: "\u017e", 0x9f: "\u0178",
}


def parse_tounicode(cmap: bytes) -> dict[int, str]:
    """解析 ToUnicode CMap，返回 {字符码: 文本}。"""
    table: dict[int, str] = {}
    for m in re.finditer(rb"beginbfchar(.*?)endbfchar", cmap, re.S):
        for src, dst in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)):
            try:
                code = int(src, 16)
                text = bytes.fromhex(dst.decode()).decode("utf-16-be", "replace")
                table[code] = text
            except Exception:  # noqa: BLE001
                continue
    for m in re.finditer(rb"beginbfrange(.*?)endbfrange", cmap, re.S):
        block = m.group(1)
        for lo, hi, dst in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block):
            try:
                start, end = int(lo, 16), int(hi, 16)
                base = bytes.fromhex(dst.decode()).decode("utf-16-be", "replace")
                for k in range(start, min(end, start + 512) + 1):
                    table[k] = chr(ord(base[0]) + (k - start)) if base else ""
            except Exception:  # noqa: BLE001
                continue
    return table


class Font:
    """一个 PDF 字体的解码方式。"""

    def __init__(self, body: bytes, objects: dict[int, bytes]):
        self.two_byte = b"/Type0" in body or b"Identity-H" in body
        self.tounicode: dict[int, str] = {}
        self.diffs: dict[int, str] = {}
        # ToUnicode
        tu = re.search(rb"/ToUnicode\s+(\d+)\s+\d+\s+R", body)
        if tu:
            target = objects.get(int(tu.group(1)), b"")
            self.tounicode = parse_tounicode(stream_bytes(target))
        # Differences 编码
        enc = re.search(rb"/Encoding\s*(\d+)\s+\d+\s+R", body)
        enc_body = objects.get(int(enc.group(1)), b"") if enc else b""
        if not enc_body:
            enc_body = body
        diffs = re.search(rb"/Differences\s*\[(.*?)\]", enc_body, re.S)
        if diffs:
            cur = 0
            for tok in re.findall(rb"/?([0-9]+|/[A-Za-z0-9_.]+)", diffs.group(1)):
                if tok.isdigit():
                    cur = int(tok)
                else:
                    self.diffs[cur] = tok.decode("latin-1").lstrip("/")
                    cur += 1

    def decode(self, chars: str) -> str:
        out = []
        if self.two_byte:
            codes = [ord(chars[i]) << 8 | ord(chars[i + 1]) for i in range(0, len(chars) - 1, 2)]
        else:
            codes = [ord(c) for c in chars]
        for code in codes:
            if code in self.tounicode:
                out.append(self.tounicode[code])
                continue
            if code in self.diffs:
                out.append(_glyph_to_char(self.diffs[code]))
                continue
            if code in EXTRA_MAP:
                out.append(EXTRA_MAP[code])
                continue
            if 0x80 <= code <= 0x9F and code in WINANSI_HIGH:
                out.append(WINANSI_HIGH[code])
                continue
            out.append(chr(code))
        return "".join(out)


GLYPH_NAMES = {
    "space": " ", "quotesingle": "'", "quotedblleft": "\u201c", "quotedblright": "\u201d",
    "quoteleft": "\u2018", "quoteright": "\u2019", "endash": "\u2013", "emdash": "\u2014",
    "bullet": "\u2022", "period": ".", "comma": ",", "colon": ":", "semicolon": ";",
    "hyphen": "-", "slash": "/", "backslash": "\\", "parenleft": "(", "parenright": ")",
    "bracketleft": "[", "bracketright": "]", "braceleft": "{", "braceright": "}",
    "less": "<", "greater": ">", "equal": "=", "plus": "+", "minus": "-", "asterisk": "*",
    "percent": "%", "numbersign": "#", "ampersand": "&", "at": "@", "underscore": "_",
    "quotedbl": '"', "exclam": "!", "question": "?", "bar": "|", "asciitilde": "~",
    "fi": "fi", "fl": "fl", "ff": "ff", "ffi": "ffi", "ffl": "ffl",
    "degree": "\u00b0", "multiply": "\u00d7", "divide": "\u00f7", "plusminus": "\u00b1",
    "approximatelyequal": "\u2248", "notequal": "\u2260", "lessequal": "\u2264",
    "greaterequal": "\u2265", "infinity": "\u221e", "partialdiff": "\u2202",
    "Delta": "\u0394", "Omega": "\u03a9", "alpha": "\u03b1", "beta": "\u03b2",
    "gamma": "\u03b3", "delta": "\u03b4", "epsilon": "\u03b5", "mu": "\u03bc",
    "pi": "\u03c0", "sigma": "\u03c3", "omega": "\u03c9", "Angstrom": "\u00c5",
    "dotlessi": "\u0131", "ae": "\u00e6", "oe": "\u0153", "germandbls": "\u00df",
}


def _glyph_to_char(name: str) -> str:
    if not name:
        return ""
    if name in GLYPH_NAMES:
        return GLYPH_NAMES[name]
    # uniXXXX / uXXXX
    m = re.fullmatch(r"uni([0-9A-Fa-f]{4})", name)
    if m:
        return chr(int(m.group(1), 16))
    m = re.fullmatch(r"u([0-9A-Fa-f]{4,6})", name)
    if m:
        return chr(int(m.group(1), 16))
    if len(name) == 1:
        return name
    return ""


# --------------------------------------------------------------------------- #
# 内容流 → 文本
# --------------------------------------------------------------------------- #

STRING_RE = re.compile(rb"\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]*>", re.S)
TOKEN_RE = re.compile(
    rb"/([A-Za-z0-9_.#+-]+)\s+[-\d.]+\s+Tf"          # g1: 选字体
    rb"|\[(.*?)\]\s*TJ"                              # g2: 数组
    rb"|(\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]*>)\s*(?:Tj|'|\")"   # g3: 单串
    rb"|(T\*|Td|TD|ET)"                              # g4: 换行/段落
    rb"|(-?[\d.]+)\s+(-?[\d.]+)\s+Td"                # g5,g6: 相对位移
    rb"|(-?[\d.]+)\s+(-?[\d.]+)\s+Tm",               # g7,g8: 绝对定位
    re.S,
)

PAGE_RE = re.compile(rb"/Type\s*/Page\b")


def _unescape_pdf_string(s: bytes) -> str:
    """把 PDF 字面串（含 \\ooo 八进制）解成字符码序列（latin-1 一个字符一个码）。"""
    out = bytearray()
    i = 0
    while i < len(s):
        c = s[i]
        if c == 0x5C and i + 1 < len(s):  # 反斜杠
            nxt = s[i + 1]
            if 0x30 <= nxt <= 0x37:  # 八进制
                j = i + 1
                oct_digits = b""
                while j < len(s) and len(oct_digits) < 3 and 0x30 <= s[j] <= 0x37:
                    oct_digits += bytes([s[j]])
                    j += 1
                out.append(int(oct_digits, 8) & 0xFF)
                i = j
                continue
            mapping = {0x6E: 10, 0x72: 13, 0x74: 9, 0x62: 8, 0x66: 12,
                       0x28: 0x28, 0x29: 0x29, 0x5C: 0x5C}
            out.append(mapping.get(nxt, nxt))
            i += 2
            continue
        out.append(c)
        i += 1
    return out.decode("latin-1")


def _hex_to_codes(hexstr: bytes) -> str:
    digits = re.sub(rb"[^0-9A-Fa-f]", b"", hexstr)
    if len(digits) % 2:
        digits += b"0"
    return bytes.fromhex(digits.decode()).decode("latin-1")


def content_to_text(content: bytes, fonts: dict[str, Font]) -> str:
    """把一页的内容流按出现顺序解成文本（保持大致行结构）。"""
    return content_to_lines(content, fonts)


def content_to_lines(content: bytes, fonts: dict[str, Font]) -> str:
    """把内容流解成文本，用 PDF 的定位信息还原行：输出行首带 x 坐标。

    形如 ``12.3|basisRotation This enables rotation …``——这样上层就能用
    “行首 x 坐标 + 首词是否 camelCase”可靠地识别小标题式的关键词。
    """
    lines: list[tuple[float, float, str]] = []
    cur: list[str] = []
    cur_x = cur_y = 0.0
    current: Font | None = None

    def flush() -> None:
        nonlocal cur, cur_x, cur_y
        if cur:
            text = "".join(cur).strip()
            if text:
                lines.append((cur_y, cur_x, text))
        cur = []

    for m in TOKEN_RE.finditer(content):
        if m.group(1):
            current = fonts.get(m.group(1).decode("latin-1"))
            continue
        if m.group(7) is not None and m.group(8) is not None:  # Tm（绝对定位）
            y, x = float(m.group(7)), float(m.group(8))
            if cur_y and abs(y - cur_y) > 0.5:
                flush()
            cur_y, cur_x = y, x
            continue
        if m.group(5) is not None and m.group(6) is not None:  # Td（相对定位）
            try:
                dy, dx = float(m.group(6)), float(m.group(5))
            except ValueError:
                continue
            if cur and abs(dy) > 0.5:
                flush()
                cur_y -= dy
                cur_x = dx
            else:
                cur_x += dx
            continue
        if m.group(2) is not None:  # TJ 数组
            for sm in STRING_RE.finditer(m.group(2)):
                tok = sm.group(0)
                codes = (_hex_to_codes(tok[1:-1]) if tok.startswith(b"<")
                         else _unescape_pdf_string(tok[1:-1]))
                cur.append(current.decode(codes) if current else codes)
            continue
        if m.group(3):  # Tj / ' / "
            tok = m.group(3)
            codes = (_hex_to_codes(tok[1:-1]) if tok.startswith(b"<")
                     else _unescape_pdf_string(tok[1:-1]))
            cur.append(current.decode(codes) if current else codes)
            continue
        if m.group(4) in (b"T*", b"TD"):
            flush()
    flush()

    # 按 y 从大到小（PDF 坐标 y 向上）排序，同 y 按 x
    if not lines:
        return ""
    out = []
    for y, x, text in lines:
        out.append(f"{x:.0f}|{text}")
    return "\n".join(out)


def extract_pages(raw: bytes, lines: bool = False) -> list[str]:
    """返回按页顺序的文本列表。``lines=True`` 时每行带 x 坐标前缀。"""
    objects = load_objects(raw)
    page_nums = sorted(num for num, body in objects.items()
                       if PAGE_RE.search(body) and b"/Pages" not in body[:200])
    font_cache: dict[int, Font] = {}

    def fonts_of(body: bytes) -> dict[str, Font]:
        fonts: dict[str, Font] = {}
        fm = re.search(rb"/Font\s*(\d+)\s+\d+\s+R", body)
        font_dict = objects.get(int(fm.group(1)), b"") if fm else b""
        if not font_dict:
            fm2 = re.search(rb"/Font\s*<<(.*?)>>", body, re.S)
            font_dict = fm2.group(1) if fm2 else b""
        for name, num in re.findall(rb"/([A-Za-z0-9]+)\s+(\d+)\s+\d+\s+R", font_dict):
            fnum = int(num)
            if fnum not in font_cache:
                font_cache[fnum] = Font(objects.get(fnum, b""), objects)
            fonts[name.decode("latin-1")] = font_cache[fnum]
        return fonts

    pages: list[str] = []
    for num in page_nums:
        body = objects[num]
        fonts = fonts_of(body)
        contents = re.findall(rb"/Contents\s+(\d+)\s+\d+\s+R", body)
        if not contents:
            arr = re.search(rb"/Contents\s*\[(.*?)\]", body, re.S)
            contents = re.findall(rb"(\d+)\s+\d+\s+R", arr.group(1)) if arr else []
        chunk = []
        for cnum in contents:
            data = stream_bytes(objects.get(int(cnum), b""))
            if data:
                chunk.append(content_to_text(data, fonts) if not lines
                             else content_to_lines(data, fonts))
        if chunk:
            pages.append("\n".join(chunk))
    return pages


def extract_file(path: str, lines: bool = False) -> list[str]:
    with open(path, "rb") as fh:
        return extract_pages(fh.read(), lines=lines)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        pages = extract_file(p)
        print(f"===== {p}: {len(pages)} 页")
        print("\n".join(pages[:2])[:1500])
