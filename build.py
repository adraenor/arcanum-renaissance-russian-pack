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
        meta.update(version="1.0.7", minimum="2.6.0", maximum="2.9.9")
        manifest.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

        overlay = ROOT / "translations"
        interface = pack / "interface.tsv"
        added = (overlay / "interface.tsv").read_bytes()
        # An added row replaces the original translation of the same key.
        keys = {row.split(b"\t")[0] for row in added.splitlines()}
        kept = [row for row in interface.read_bytes().splitlines()
                if row.split(b"\t")[0] not in keys]
        interface.write_bytes(b"\n".join(kept) + b"\n" + added)
        for path in sorted(overlay.rglob("*")):
            if path.suffix not in {".mes", ".dlg"}:
                continue
            target = pack / path.relative_to(overlay)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())

        apply_proofreading(pack, overlay / "proofread.json")

        subprocess.run([sys.executable, str(builder), str(pack), "--output", str(ROOT / "dist")],
                       check=True)


if __name__ == "__main__":
    main()
