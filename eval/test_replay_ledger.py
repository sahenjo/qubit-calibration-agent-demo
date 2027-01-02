"""CLI regression: charge only for the follow-up that the policy actually selected."""
from pathlib import Path
import re
import subprocess
import sys
import unittest


class FollowUpLedger(unittest.TestCase):
    def test_baseline_charges_exactly_one_sweep_or_none_for_each_case(self):
        replay = Path(__file__).with_name("replay.py")
        output = subprocess.run(
            [sys.executable, "-B", str(replay)], check=True,
            text=True, capture_output=True, timeout=30,
        ).stdout
        # The public protocol specifies 161 frequencies, 4,096 shots each.
        # Neither the production COST constant nor the observed choices set this oracle.
        rows = re.findall(r"^(case\d+): .*?; (\d+) follow-up shots\)$", output, re.MULTILINE)
        self.assertCountEqual(
            [(case, int(shots)) for case, shots in rows],
            [("case01", 0), ("case02", 659456), ("case03", 659456),
             ("case04", 659456), ("case05", 0)],
        )
