"""C32 synthetic-only reference. Python stdlib; no network, orders or real keys."""
import hashlib, hmac, json, sqlite3, tempfile, unittest
from pathlib import Path

PARENT = 'e6380cb6a2768dec922f0961db2eda4f242f87ce'

def encode(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def digest(x): return hashlib.sha256(encode(x)).hexdigest()
def require(ok, reason):
    if not ok: raise ValueError(reason)
def integer(x): return type(x) is int

def signed(body, key):
    return {'body': json.loads(encode(body)), 'mac': hmac.new(key, encode(body), 'sha256').hexdigest()}

class Ledger:
    def __init__(self, path, authority, expected_hash, trust):
        self._authority = encode(authority); self.version = hashlib.sha256(self._authority).hexdigest()
        require(self.version == expected_hash, 'authority pin')
        self._trust = dict(trust)
        require(set(self._trust) == set(self.a['issuers']), 'trust scope')
        for name, key in self._trust.items():
            require(hashlib.sha256(key).hexdigest() == self.a['issuers'][name], 'issuer pin')
        self.db = sqlite3.connect(path, isolation_level=None, timeout=5)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS forecasts(id TEXT PRIMARY KEY,slot TEXT UNIQUE NOT NULL,body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS scores(id TEXT PRIMARY KEY REFERENCES forecasts(id), receipt TEXT NOT NULL, result TEXT NOT NULL);''')
        for t in ('meta','forecasts','scores'):
            for op in ('UPDATE','DELETE'):
                self.db.execute(f"CREATE TRIGGER IF NOT EXISTS no_{t}_{op} BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'append only'); END")
        self.db.execute('INSERT OR IGNORE INTO meta VALUES (?,?)', ('authority',self.version))
        require(self.db.execute("SELECT v FROM meta WHERE k='authority'").fetchone()[0]==self.version,'ledger authority mismatch')
        self.slots = {}
        for o in self.a['opportunities']:
            key = self.slot(o); require(key not in self.slots,'duplicate opportunity'); self.slots[key] = (o['start'],o['end'])
    @property
    def a(self): return json.loads(self._authority)
    def slot(self,g):
        require(all(integer(g[k]) for k in ('start','end')) and g['start']<g['end'],'window')
        s=self.a['sessions'].get(g['session']); i=self.a['instruments'].get(g['contract'])
        require(s and s['start']<=g['start']<g['end']<=s['end'],'session')
        require(i and i['listed']<=g['start']<g['end']<=i['expiry'],'instrument lifetime')
        require(g['side'] in ('top','bottom'),'side')
        return encode([g['contract'],s['id'],g['side']]).decode()
    def register(self,id,g,inputs):
        k=self.slot(g); require(self.slots.get(k)==(g['start'],g['end']),'opportunity exact window')
        require(type(id) is str and id and integer(g['issue']) and integer(g['target']) and g['target']>0 and g['issue']<g['start'],'forecast')
        require(inputs and all(all(integer(x.get(t)) for t in ('event','published','received')) and x['event']<=x['published']<=x['received']<=g['issue'] and x.get('source') in self.a['input_sources'] for x in inputs),'as-of input')
        frozen=dict(g,session=self.a['sessions'][g['session']]['id'],inputs=inputs,authority=self.version)
        self.db.execute('INSERT INTO forecasts VALUES (?,?,?)',(id,k,encode(frozen).decode()))
    def evaluate(self,id,rows,receipt,now):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            found=self.db.execute('SELECT body FROM forecasts WHERE id=?',(id,)).fetchone(); require(found,'unknown forecast')
            require(not self.db.execute('SELECT 1 FROM scores WHERE id=?',(id,)).fetchone(),'already scored')
            g=json.loads(found[0]); b=receipt['body']; key=self._trust.get(b.get('issuer'))
            require(key and hmac.compare_digest(receipt['mac'],hmac.new(key,encode(b),'sha256').hexdigest()),'signature')
            require(all(b.get(k)==g[k] for k in ('contract','session','start','end','authority')),'receipt scope')
            require(b.get('stream')==self.a['stream'] and b.get('complete') is True and b.get('gaps')==[],'coverage')
            require(all(integer(x) for x in (b.get('published'),b.get('received'),now)) and g['end']<=b['published']<=b['received']<=now,'receipt time')
            require(rows and b.get('count')==len(rows) and b.get('digest')==digest(rows),'row binding')
            prev=None
            for r in rows:
                require(r['contract']==g['contract'] and all(integer(r.get(k)) for k in ('t','p','seq')) and r['p']>0 and r['seq']>=0 and g['start']<=r['t']<g['end'],'tick')
                require(prev is None or (r['t']>=prev['t'] and r['seq']==prev['seq']+1),'sequence or gap'); prev=r
            require(b.get('first')==rows[0]['seq'] and b.get('last')==rows[-1]['seq'],'sequence bounds')
            prices=[r['p'] for r in rows]; target=g['target']; top=g['side']=='top'; extreme=(max if top else min)(prices)
            hit=prices.index(target) if target in prices else None
            result={'error':abs(extreme-target),'exact':extreme==target,'touch':hit is not None,'adverse':None if hit is None else max([0]+[(p-target)*(1 if top else -1) for p in prices[hit:]])}
            self.db.execute('INSERT INTO scores VALUES (?,?,?)',(id,digest(b),encode(result).decode())); self.db.execute('COMMIT'); return result
        except BaseException:
            self.db.execute('ROLLBACK'); raise
    def counts(self):
        return (len(self.slots),self.db.execute('SELECT count(*) FROM forecasts').fetchone()[0],self.db.execute('SELECT count(*) FROM scores').fetchone()[0])
    def close(self): self.db.close()
