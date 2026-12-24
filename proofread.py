"""Apply approved display-field fixes to exact files in the temporary pack."""
import hashlib
import json
import re
import unicodedata

DLG = re.compile(r"\{(\d+)\}" + r"\{([^{}]*)\}" * 6)
MES = re.compile(r"\{(\d+)\}\{([^{}]*)\}")
PATH = re.compile(r"(?:global|module)/(?:dlg/[A-Za-z0-9_]+\.dlg|mes/[A-Za-z0-9_]+\.mes)")
TOKENS = re.compile(r"\d+|@\w+@|\[|\]|%(?:\d+\$)?[-+#0 ]*\d*(?:\.\d+)?[hlLzjt]*[a-zA-Z%]")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate proofreading member: {key}")
        result[key] = value
    return result


def revise(raw, entry):
    name = entry["file"]
    if digest(raw) != entry["before_sha256"]:
        raise ValueError(f"Proofreading file has changed: {name}")
    pattern = DLG if name.endswith(".dlg") else MES
    field_index = {"text": 2, "female": 3} if pattern is DLG else {"text": 2}
    edits = {}
    for item in entry["fields"]:
        key = (item["record"], item["field"])
        if key in edits or key[1] not in field_index:
            raise ValueError(f"Duplicate or invalid proofreading field: {name} {key}")
        edits[key] = item
    if not edits:
        raise ValueError(f"Empty proofreading entry: {name}")

    text = raw.decode("utf-8")
    seen = set()
    spans = []
    for match in pattern.finditer(text):
        for field, index in field_index.items():
            key = (match.group(1), field)
            if key not in edits:
                continue
            item = edits[key]
            old = match.group(index)
            new = item["after"]
            if key in seen or digest(old.encode()) != item["before_sha256"]:
                raise ValueError(f"Duplicate or changed proofreading record: {name} {key}")
            if (not new or new == old or any(c in new for c in "{}\r\n\0")
                    or not unicodedata.is_normalized("NFC", new)
                    or TOKENS.findall(old) != TOKENS.findall(new)):
                raise ValueError(f"Invalid proofreading display text: {name} {key}")
            start, end = match.span(index)
            spans.append((start, end, new))
            seen.add(key)
    if seen != set(edits):
        raise ValueError(f"Missing proofreading records: {name} {sorted(set(edits) - seen)}")

    # Rewrite only the matching display fields, not record separators or scripts.
    for start, end, new in reversed(spans):
        text = text[:start] + new + text[end:]
    revised = text.encode("utf-8")
    if digest(revised) != entry["after_sha256"]:
        raise ValueError(f"Unexpected proofreading result: {name}")
    return revised


def apply_proofreading(pack, source):
    entries = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    replacements = {}
    for entry in entries:
        name = entry["file"]
        if not PATH.fullmatch(name) or name in replacements:
            raise ValueError(f"Invalid or duplicate proofreading path: {name}")
        file = pack / name
        if not file.is_file():
            raise ValueError(f"Missing proofreading file: {name}")
        replacements[name] = revise(file.read_bytes(), entry)
    if not replacements:
        raise ValueError("Empty proofreading layer")
    # Validate the entire layer before the first write to the temporary pack.
    for name, data in replacements.items():
        (pack / name).write_bytes(data)
