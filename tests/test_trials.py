import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from trials import FIELDS, load, summarize


class TrialTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "trials.csv"

    def row(self, **changes):
        row = dict(trial_id="1", task="robot-to-person", outcome="success",
                   unexpected_other_arm_motion="no", returned_home="yes",
                   prompt="Synthetic test prompt", notes="")
        row.update(changes)
        return row

    def save(self, rows):
        with self.path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def test_stopped_and_unknown_remain_visible(self):
        self.save([
            self.row(),
            self.row(trial_id="2", outcome="stopped", unexpected_other_arm_motion="yes",
                     returned_home="unknown", prompt=""),
            self.row(trial_id="3", task="person-to-robot", outcome="failure"),
        ])
        data = summarize(load(self.path))
        overall = data["overall"]
        self.assertAlmostEqual(overall["success_rate"], 1 / 3)
        self.assertEqual(overall["outcomes"], {"success": 1, "failure": 1, "stopped": 1})
        self.assertEqual(overall["returned_home"]["unknown"], 1)
        self.assertEqual(overall["missing_prompt_trial_ids"], ["2"])
        self.assertEqual(overall["unexpected_motion_trial_ids"], ["2"])
        self.assertEqual(data["by_task"]["robot-to-person"]["success_rate"], .5)

    def test_invalid_records_are_rejected(self):
        for rows in [
            [self.row(), self.row()],
            [self.row(outcome="maybe")],
            [self.row(task="unknown")],
            [self.row(returned_home="")],
            [self.row(trial_id="")],
            [],
        ]:
            self.save(rows)
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                load(self.path)

    def test_malformed_csv_and_blank_template(self):
        with self.assertRaisesRegex(ValueError, "no trials"):
            load(ROOT / "trials-template.csv")
        self.path.write_text(",".join(FIELDS) + chr(10) + "1,robot-to-person" + chr(10))
        with self.assertRaises(ValueError):
            load(self.path)

    def test_cli_exports_and_preserves_existing_files(self):
        self.save([self.row(prompt="Pick up, then hand over", notes="Arabic: تجربة")])
        out = Path(self.tmp.name) / "summary.json"
        cmd = [sys.executable, str(ROOT / "trials.py"), str(self.path), "--output", str(out)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(out.read_text())["overall"]["trials"], 1)
        original = out.read_bytes()
        p = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertEqual(out.read_bytes(), original)
