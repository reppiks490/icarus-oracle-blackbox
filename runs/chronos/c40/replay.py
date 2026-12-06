"""Verify the exact-byte bundle and replay C40 in a new temporary directory."""
import base64, hashlib, json, pathlib, subprocess, sys, tempfile
BUNDLE = pathlib.Path(__file__).with_name("replay_bundle.json")
EXPECTED = {"c32.py","c33.py","c36_ledger.py","c37.py","c38.py","c39.py","c40.py","red_c40.py","test_c32.py","test_c33.py","test_c36.py","test_c38.py","test_c40.py","test_x40.py","x40.py"}
def main():
    bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
    assert bundle["format"] == "c40-exact-byte-replay.v1"
    assert bundle["parent"] == "17b50579837b03e1ac83dc809a27db723a138dbb"
    assert set(bundle["files"]) == EXPECTED
    with tempfile.TemporaryDirectory(prefix="chronos_c40_replay_") as d:
        root = pathlib.Path(d)
        for name, record in bundle["files"].items():
            raw = base64.b64decode(record["base64"], validate=True)
            assert len(raw) == record["size"]
            assert hashlib.sha256(raw).hexdigest() == record["sha256"]
            (root / name).write_bytes(raw)
        print("Verified exact bytes: 15/15", flush=True)
        red = subprocess.run([sys.executable,"red_c40.py"],cwd=root)
        assert red.returncode == 1, red.returncode
        print("RED_EXIT=1 (expected; inspect both assertion failures)", flush=True)
        green = subprocess.run([sys.executable,"-m","unittest","-v","test_c40","test_c32","test_c33","test_c36","test_c38","test_x40","c39"],cwd=root)
        print("GREEN_EXIT="+str(green.returncode), flush=True)
        return green.returncode
if __name__ == "__main__":
    sys.exit(main())
