"""Exact-byte replay of the checked-in Phase XXII seed, not the full V14 archive."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_BYTES = 5659
BENCHMARK_SHA256 = "0bc3137cba32183538dcfe80fc90558a3af34751336acba8cf6921009eec39ac"


class FrozenPhase22ReproducibilityTests(unittest.TestCase):
    def test_checked_in_seed_replays_frozen_benchmark(self):
        outputs = []
        # Preserve one frozen UTF-8/LF byte stream on Windows and POSIX hosts.
        # The benchmark source and its JSON serialization remain unchanged.
        bootstrap = (
            "import os, runpy, sys; "
            "sys.path.insert(0, os.path.dirname(sys.argv[1])); "
            "sys.stdout.reconfigure(encoding='utf-8', newline='\\n'); "
            "runpy.run_path(sys.argv[1], run_name='__main__')"
        )
        command = [sys.executable, "-c", bootstrap, str(ROOT / "code" / "phase22_benchmark.py")]
        for seed in ("0", "1"):
            environment = os.environ.copy()
            environment["PYTHONHASHSEED"] = seed
            try:
                result = subprocess.run(
                    command,
                    cwd=ROOT,
                    env=environment,
                    capture_output=True,
                    check=True,
                    timeout=30,
                )
            except subprocess.CalledProcessError as exc:
                self.fail(
                    f"Checked-in Phase XXII seed benchmark exited {exc.returncode} "
                    f"for hash seed {seed}: {exc.stderr.decode('utf-8', errors='replace')[-2000:]}"
                )
            except (OSError, subprocess.TimeoutExpired) as exc:
                self.fail(f"Checked-in Phase XXII seed benchmark could not complete: {exc}")
            outputs.append(result.stdout)

        self.assertEqual(
            outputs[0],
            outputs[1],
            "Checked-in Phase XXII seed benchmark differs between fresh processes/hash seeds",
        )
        self.assertEqual(
            (len(outputs[0]), hashlib.sha256(outputs[0]).hexdigest()),
            (BENCHMARK_BYTES, BENCHMARK_SHA256),
            "Frozen Phase XXII seed benchmark bytes changed. Review the source/fixture "
            "change against the frozen research baseline before changing this pin; "
            "this check makes no full-archive or forecast-accuracy claim.",
        )


if __name__ == "__main__":
    unittest.main()
