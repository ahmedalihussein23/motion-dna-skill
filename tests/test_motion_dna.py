import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import motion_dna


class MotionDNATests(unittest.TestCase):
    def manifest(self):
        return {"name":"demo-motion","tracks":[{"id":"fade","property":"opacity","duration_ms":180,"keyframes":[{"offset":0,"value":0},{"offset":1,"value":1}]}]}

    def test_generates_css_and_reduced_motion_fallback(self):
        css, warnings = motion_dna.generate(self.manifest())
        self.assertIn("@keyframes demo-motion-fade", css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertEqual(warnings, [])

    def test_warns_on_long_sequence_without_claiming_performance_measurement(self):
        data = self.manifest(); data["tracks"][0]["duration_ms"] = 800
        _, warnings = motion_dna.generate(data)
        self.assertEqual(len(warnings), 1)

    def test_rejects_injected_property_and_string_value(self):
        data = self.manifest(); data["tracks"][0]["property"] = "background; color"
        with self.assertRaises(ValueError): motion_dna.generate(data)
        data = self.manifest(); data["tracks"][0]["keyframes"][0]["value"] = "url(javascript:1)"
        with self.assertRaises(ValueError): motion_dna.generate(data)
        data = self.manifest(); data["tracks"][0]["easing"] = "ease; color:red"
        with self.assertRaises(ValueError): motion_dna.generate(data)

    def test_reduced_motion_selects_generated_track_classes(self):
        css, _ = motion_dna.generate(self.manifest())
        self.assertIn("@media (prefers-reduced-motion: reduce) { .fade", css)

    def test_rejects_duplicate_ids_and_bad_offsets(self):
        data = self.manifest(); data["tracks"].append(dict(data["tracks"][0]))
        with self.assertRaises(ValueError): motion_dna.generate(data)

    def test_rejects_non_finite_or_duplicate_keyframes_and_oversized_input(self):
        data = self.manifest(); data["tracks"][0]["keyframes"][1]["value"] = float("nan")
        with self.assertRaisesRegex(ValueError, "numeric"):
            motion_dna.generate(data)
        data = self.manifest(); data["tracks"][0]["keyframes"] = [{"offset": 0, "value": 0}, {"offset": 0, "value": .5}, {"offset": 1, "value": 1}]
        with self.assertRaisesRegex(ValueError, "unique"):
            motion_dna.generate(data)
        data = self.manifest(); data["tracks"] *= 31
        with self.assertRaisesRegex(ValueError, "30 tracks"):
            motion_dna.generate(data)
        data = self.manifest(); data["tracks"][0]["keyframes"][1]["offset"] = 0.5
        with self.assertRaises(ValueError): motion_dna.generate(data)

    def test_all_examples_and_cli(self):
        self.assertEqual(len(list((ROOT / "examples").glob("*.json"))), 3)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "motion.css"
            result = subprocess.run([sys.executable, str(ROOT / "scripts/motion_dna.py"), str(ROOT / "examples/hover-feedback.json"), "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("@keyframes", out.read_text())


if __name__ == "__main__": unittest.main()
