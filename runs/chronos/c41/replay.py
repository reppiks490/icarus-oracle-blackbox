"""Replay pinned C40 + C41 from the checked-out successor commit; Python stdlib only."""
import base64, hashlib, json, pathlib, subprocess, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
def read_bundle(path, expected_blob, expected_format, expected_parent, expected_count):
    raw=path.read_bytes()
    actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if actual!=expected_blob: raise ValueError("Git blob mismatch: "+str(path))
    obj=json.loads(raw)
    if obj["format"]!=expected_format or obj["parent"]!=expected_parent or len(obj["files"])!=expected_count: raise ValueError("bundle identity")
    files={}
    for name,record in obj["files"].items():
        if pathlib.Path(name).name!=name or not name.endswith(".py"): raise ValueError("unsafe name")
        content=base64.b64decode(record["base64"],validate=True)
        if len(content)!=record["size"] or hashlib.sha256(content).hexdigest()!=record["sha256"]: raise ValueError("file hash: "+name)
        files[name]=content
    return files
def main():
    if sys.platform!="win32": raise SystemExit("C41 Windows acceptance requires Windows Python")
    p=read_bundle(HERE.parent/"c40"/"replay_bundle.json","71d9e66f4065e7e7a27b660483a1958a7c6e3e99","c40-exact-byte-replay.v1","17b50579837b03e1ac83dc809a27db723a138dbb",15)
    s=read_bundle(HERE/"successor_bundle.json","778a0895fe2e937602e8028b9b4275cc2d85ef7c","c41-exact-byte-replay.v1","c753c26e9836f6059323418b8d8dbc486cf51c39",3)
    if set(p)&set(s): raise ValueError("overlapping sources")
    with tempfile.TemporaryDirectory(prefix="c41_replay_") as d:
        for n,b in (p|s).items(): (pathlib.Path(d)/n).write_bytes(b)
        print("Verified 18/18 exact source bytes",flush=True)
        red=subprocess.run([sys.executable,"red_c41.py"],cwd=d,capture_output=True,text=True,timeout=60)
        print(red.stdout,red.stderr,sep="",flush=True)
        if red.returncode!=1 or "SECOND_WRITER_OPENED" not in red.stdout or "C40 permits concurrent writer construction" not in red.stderr: raise SystemExit("Unexpected RED")
        print("RED_EXIT=1 (expected)",flush=True)
        result=subprocess.run([sys.executable,"-m","unittest","-v","test_c41.C41","test_c40","test_c32","test_c33","test_c36","test_c38","test_x40","c39"],cwd=d,timeout=180)
        print("GREEN_EXIT="+str(result.returncode),flush=True)
        return result.returncode
if __name__=="__main__":sys.exit(main())
