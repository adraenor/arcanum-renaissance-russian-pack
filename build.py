"""Apply the translation update to the verified release and build with Renaissance."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from proofread import apply_proofreading

ROOT = Path(__file__).resolve().parent
BASE_SHA256 = "687d2819e84a1ad3a5e19fa3fe4b7d5bbf0f690a44ac6c835a965e819413e964"

# Rows of the original release that translations/interface.tsv replaces.
REPLACED = {b"Advanced"}


def merge_interface(original, added):
    def key(row):
        return row.split(b"\t")[0]

    keys = {key(row) for row in added.splitlines() if row and not row.startswith(b"#")}
    kept = [row for row in original.rstrip(b"\r\n").splitlines() if key(row) not in REPLACED]
    repeated = keys & {key(row) for row in kept if row}
    if repeated or not REPLACED <= keys:
        raise ValueError(f"Unexpected interface rows: {sorted(repeated | (REPLACED - keys))}")
    return b"\n".join(kept) + b"\n" + added


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Original arcanum-ru-1.0.1.zip")
    parser.add_argument("renaissance", type=Path, help="Arcanum Renaissance source directory")
    args = parser.parse_args()
    builder = args.renaissance / "tools/language-packs/pack.py"
    if not builder.is_file():
        parser.error(f"Cannot find {builder}")
    with tempfile.TemporaryDirectory() as work:
        pack = Path(work)
        with args.archive.open("rb") as source:
            if hashlib.sha256(source.read()).hexdigest() != BASE_SHA256:
                parser.error("Expected the original arcanum-ru-1.0.1.zip")
            with ZipFile(source) as archive:
                archive.extractall(pack)

        manifest = pack / "pack.json"
        meta = json.loads(manifest.read_text(encoding="utf-8"))
        meta.pop("files")
        meta.update(version="1.0.11", minimum="2.7.4", maximum="2.9.9")
        manifest.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

        overlay = ROOT / "translations"
        interface = pack / "interface.tsv"
        interface.write_bytes(merge_interface(
            interface.read_bytes(), (overlay / "interface.tsv").read_bytes()))
        for path in sorted(overlay.rglob("*")):
            if path.suffix not in {".mes", ".dlg", ".srt"}:
                continue
            target = pack / path.relative_to(overlay)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())

        apply_proofreading(pack, overlay / "proofread.json")

        subprocess.run([sys.executable, str(builder), str(pack), "--output", str(ROOT / "dist")],
                       check=True)


if __name__ == "__main__":
    main()
