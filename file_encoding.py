import codecs
from pathlib import Path


def read_document(path):
    raw = Path(path).read_bytes()

    bom = b""

    if raw.startswith(codecs.BOM_UTF32_LE):
        encoding = "utf-32-le"
        bom = codecs.BOM_UTF32_LE

    elif raw.startswith(codecs.BOM_UTF32_BE):
        encoding = "utf-32-be"
        bom = codecs.BOM_UTF32_BE

    elif raw.startswith(codecs.BOM_UTF8):
        encoding = "utf-8"
        bom = codecs.BOM_UTF8

    elif raw.startswith(codecs.BOM_UTF16_LE):
        encoding = "utf-16-le"
        bom = codecs.BOM_UTF16_LE

    elif raw.startswith(codecs.BOM_UTF16_BE):
        encoding = "utf-16-be"
        bom = codecs.BOM_UTF16_BE

    else:
        try:
            raw.decode("utf-8")
            encoding = "utf-8"
        except UnicodeDecodeError:
            encoding = "cp1252"

    content = raw[len(bom):].decode(encoding)

    crlf = content.count("\r\n")
    lf = content.count("\n") - crlf
    cr = content.count("\r") - crlf

    if crlf and crlf >= max(lf, cr):
        newline = "\r\n"
    elif cr and cr > lf:
        newline = "\r"
    else:
        newline = "\n"

    content = content.replace("\r\n", "\n").replace("\r", "\n")

    return content, encoding, bom, newline


def write_document(path, content, encoding, bom, newline):
    content = content.replace("\n", newline)

    data = bom + content.encode(encoding, errors="strict")

    Path(path).write_bytes(data)


def encoding_name(encoding, bom):
    names = {
        "utf-8": "UTF-8",
        "cp1252": "Windows-1252",
        "utf-16-le": "UTF-16 LE",
        "utf-16-be": "UTF-16 BE",
        "utf-32-le": "UTF-32 LE",
        "utf-32-be": "UTF-32 BE",
    }

    name = names.get(encoding, encoding.upper())

    if bom:
        name += " BOM"

    return name
