"""Reproduce the C44 RED and GREEN evidence from exact pinned source bytes."""
import base64,hashlib,json,os,pathlib,subprocess,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def unpack(path,blob,expected_count):
 b=path.read_bytes();need(gitblob(b)==blob,"bundle blob "+path.name)
 r=json.loads(b);need(len(r["files"])==expected_count,"file count")
 out={}
 for n,v in r["files"].items():
  need(pathlib.Path(n).name==n and n.endswith(".py"),"unsafe filename")
  raw=base64.b64decode(v["base64"],validate=True)
  need(len(raw)==v["size"] and sha(raw)==v["sha256"],"source pin "+n)
  out[n]=raw
 return out
def main():
 need(sys.platform=="win32","Windows acceptance")
 need(len(sys.argv)==2,"usage: python replay.py <exact X41 missing_input_receipt.json>")
 raw=pathlib.Path(sys.argv[1]).read_bytes()
 need(sha(raw)=="fa4a4f9adbc278b590fd72b9a725d95d4950e156064ab44db7e4dd027a5558ee","X41 byte pin")
 p=unpack(HERE.parent/"c40"/"replay_bundle.json","71d9e66f4065e7e7a27b660483a1958a7c6e3e99",15)
 s=unpack(HERE.parent/"c41"/"successor_bundle.json","778a0895fe2e937602e8028b9b4275cc2d85ef7c",3)
 c43=(HERE.parent/"c43"/"c43_snapshot.py").read_bytes()
 need(sha(c43)=="812e08e4012b33a61a4907cd4944f7f99665233f2ca3190a84f5c97b82295009","C43 pin")
 b=json.loads((HERE/"replay_bundle.json").read_bytes())
 need(b["format"]=="chronos-c44-exact-byte-replay.v1" and b["parent"]=="499d36ebfe3a125165a770b8d2c2ee1c1d7d5cbf","C44 bundle identity")
 need(set(b["files"])=={"c44.py","test_c44_poison.py","green_c44.py","test_c44_lifecycle.py","test_c44_limits.py","run_c44.py","c42.py"},"C44 file inventory")
 extra={}
 for n,v in b["files"].items():
  d=base64.b64decode(v["base64"],validate=True)
  need(len(d)==v["size"] and sha(d)==v["sha256"],"C44 source "+n)
  extra[n]=d
 need(sha(extra["c44.py"])=="2dc0eb9cf7fee517bd005e0f77b9ed8e4edc9efa5192324a0e47f78bae4a60d0","candidate pin")
 need(sha(extra["c42.py"])=="e5de657317246d6ad52104928a24dacc024052b8a613d0551d9f482b05cd0b89","C42 pin")
 need(not set(p)&set(s) and not set(p|s)&set(extra),"source overlap")
 with tempfile.TemporaryDirectory(prefix="c44_replay_") as td:
  root=pathlib.Path(td)
  for n,d in (p|s|extra|{"c43_snapshot.py":c43,"missing_input_receipt.json":raw}).items():(root/n).write_bytes(d)
  print("VERIFIED_SOURCES=26/26; exact X41 receipt",flush=True)
  def run(args,baseline):
   x=subprocess.run([sys.executable,"-B",*args],cwd=root,env=dict(os.environ,C44_BASELINE=baseline),capture_output=True,text=True,timeout=180)
   print(x.stdout+x.stderr,flush=True);return x
  red=run(["-m","unittest","-v","test_c44_poison.Poison"],"1")
  need(red.returncode==1 and "failures=3" in red.stderr and red.stderr.count("corrected independently pinned envelope blocked after restart: conflicting intent")>=3,"unexpected poison RED")
  print("POISON_RED_EXIT=1 expected",flush=True)
  size=run(["test_c44_limits.py"],"1")
  need(size.returncode==1 and "failures=1" in size.stderr and "test_oversize_rejection_before_intent" in size.stderr,"unexpected size RED")
  print("SIZE_RED_EXIT=1 expected",flush=True)
  green=run(["run_c44.py"],"0")
  need(green.returncode==0 and "Ran 99 tests" in green.stderr,"GREEN suite")
  print("GREEN_EXIT=0",flush=True)
if __name__=="__main__":main()
