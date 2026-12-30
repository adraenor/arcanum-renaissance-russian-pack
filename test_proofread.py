"""Synthetic regression tests for exact record and field replacement."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from build import merge_interface
from proofread import apply_proofreading, digest, revise

RAW = b"// untouched\r\n{10}{Old 7 @i1@}{Alternate}{0}{0}{g:condition}{effect}\r\n{20}{Keep}{Same}{0}{0}{}{}\r\n"
AFTER = RAW.replace(b"Old 7 @i1@", "Новый 7 @i1@".encode())


def entry(raw=RAW):
    return {"file": "global/dlg/sample.dlg", "before_sha256": digest(raw),
            "after_sha256": digest(AFTER),
            "fields": [{"record": "10", "field": "text",
                        "before_sha256": digest(b"Old 7 @i1@"),
                        "after": "Новый 7 @i1@"}]}


class ProofreadTests(unittest.TestCase):
    def test_exact_display_span_and_controls(self):
        self.assertEqual(revise(RAW, entry()), AFTER)
        mes = b"{41}{Word}\r\n{42}{Keep}\r\n"
        spec = {"file": "module/mes/sample.mes", "before_sha256": digest(mes),
                "after_sha256": digest(mes.replace(b"Word", b"New")),
                "fields": [{"record": "41", "field": "text",
                            "before_sha256": digest(b"Word"), "after": "New"}]}
        self.assertEqual(revise(mes, spec), mes.replace(b"Word", b"New"))

    def test_missing_and_duplicate_record(self):
        spec = entry()
        spec["fields"][0]["record"] = "999"
        with self.assertRaisesRegex(ValueError, "Missing proofreading records"):
            revise(RAW, spec)
        duplicate = RAW + RAW
        with self.assertRaisesRegex(ValueError, "Duplicate or changed proofreading record"):
            revise(duplicate, entry(duplicate))

    def test_file_field_and_result_hashes(self):
        spec = entry()
        with self.assertRaisesRegex(ValueError, "file has changed"):
            revise(RAW + b"\n", spec)
        spec["fields"][0]["before_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "changed proofreading record"):
            revise(RAW, spec)
        spec = entry()
        spec["after_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Unexpected proofreading result"):
            revise(RAW, spec)

    def test_duplicate_invalid_field_and_control_injection(self):
        spec = entry()
        spec["fields"].append(copy.copy(spec["fields"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate or invalid proofreading field"):
            revise(RAW, spec)
        spec = entry()
        spec["fields"][0]["field"] = "script"
        with self.assertRaisesRegex(ValueError, "Duplicate or invalid proofreading field"):
            revise(RAW, spec)
        for new in ("New {script} 7 @i1@", "New 8 @i1@", "New 7 @i2@", "New 7 @i1@\n"):
            spec = entry()
            spec["fields"][0]["after"] = new
            with self.assertRaisesRegex(ValueError, "Invalid proofreading display text"):
                revise(RAW, spec)

    def test_whole_layer_validated_before_writes(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            file = root / entry()["file"]
            file.parent.mkdir(parents=True)
            file.write_bytes(RAW)
            source = root / "proofread.json"
            missing = dict(entry(), file="global/dlg/absent.dlg")
            for bad, message in ((missing, "Missing proofreading file"),
                                 (entry(), "Invalid or duplicate proofreading path"),
                                 (dict(entry(), file="../sample.dlg"), "Invalid or duplicate proofreading path")):
                source.write_text(json.dumps([entry(), bad]))
                with self.assertRaisesRegex(ValueError, message):
                    apply_proofreading(root, source)
                self.assertEqual(file.read_bytes(), RAW)
            source.write_text('[{"file":"sample.dlg","file":"different.dlg"}]')
            with self.assertRaisesRegex(ValueError, "Duplicate proofreading member"):
                apply_proofreading(root, source)
            self.assertEqual(file.read_bytes(), RAW)
            source.write_text(json.dumps([entry()]))
            apply_proofreading(root, source)
            self.assertEqual(file.read_bytes(), AFTER)

    def test_only_the_named_interface_row_is_replaced(self):
        original = b"Advanced\told\r\nInstall\tkept\r\n"
        self.assertEqual(merge_interface(original, b"Advanced\tnew\nAdded\trow\n"),
                         b"Install\tkept\nAdvanced\tnew\nAdded\trow\n")
        with self.assertRaisesRegex(ValueError, "Install"):
            merge_interface(original, b"Advanced\tnew\nInstall\tchanged\n")
        with self.assertRaisesRegex(ValueError, "Advanced"):
            merge_interface(original, b"Added\trow\n")


if __name__ == "__main__":
    unittest.main()
