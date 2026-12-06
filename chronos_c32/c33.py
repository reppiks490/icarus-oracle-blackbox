"""C33 additive synthetic-only ledger hardening; requires pinned C32 module."""
import hmac, json, re, sqlite3
from types import MappingProxyType
from c32 import Ledger as Base, digest, encode, integer, require

PARENT='a870292e951a518abd1fbd67cce20f22302e0e98'

class Ledger(Base):
    def __init__(self,path,authority,expected_hash,trust):
        super().__init__(path,authority,expected_hash,trust)
        self.slots=MappingProxyType(dict(self.slots))
        self.db.execute('PRAGMA recursive_triggers=ON')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS coverage(scope TEXT PRIMARY KEY, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rejections(seq INTEGER PRIMARY KEY, forecast_id TEXT NOT NULL, phase TEXT NOT NULL, reason TEXT NOT NULL, evidence TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS c33_forecast_conflict BEFORE INSERT ON forecasts
          WHEN EXISTS(SELECT 1 FROM forecasts WHERE id=NEW.id OR slot=NEW.slot)
          BEGIN SELECT RAISE(ABORT,'forecast conflict'); END;
        CREATE TRIGGER IF NOT EXISTS c33_score_conflict BEFORE INSERT ON scores
          WHEN EXISTS(SELECT 1 FROM scores WHERE id=NEW.id)
          BEGIN SELECT RAISE(ABORT,'score conflict'); END;
        CREATE TRIGGER IF NOT EXISTS c33_coverage_conflict BEFORE INSERT ON coverage
          WHEN EXISTS(SELECT 1 FROM coverage WHERE scope=NEW.scope)
          BEGIN SELECT RAISE(ABORT,'coverage conflict'); END;
        CREATE TRIGGER IF NOT EXISTS c33_reject_conflict BEFORE INSERT ON rejections
          WHEN EXISTS(SELECT 1 FROM rejections WHERE seq=NEW.seq)
          BEGIN SELECT RAISE(ABORT,'rejection conflict'); END;
        ''')
        for table in ('coverage','rejections'):
            for op in ('UPDATE','DELETE'):
                self.db.execute(f"CREATE TRIGGER IF NOT EXISTS c33_no_{table}_{op} BEFORE {op} ON {table} BEGIN SELECT RAISE(ABORT,'append only'); END")
        # Reject legacy partially scored databases: no silent upgrade without coverage evidence.
        require(not self.db.execute('SELECT 1 FROM scores LIMIT 1').fetchone() or self.db.execute('SELECT 1 FROM coverage LIMIT 1').fetchone(),'legacy scores require separate migration')
        for opportunity in self.a['opportunities']:
            require(integer(opportunity.get('issue')) and opportunity['issue']<opportunity['start'],'pinned cutoff')
            ids=opportunity.get('inputIds')
            require(isinstance(ids,list) and ids and len(set(ids))==len(ids),'pinned input IDs')
            require(all(i in self.a.get('inputs',{}) for i in ids),'pinned input catalog')
    def _opportunity(self,g):
        key=self.slot(g)
        matches=[o for o in self.a['opportunities'] if self.slot(o)==key]
        require(len(matches)==1,'opportunity')
        o=matches[0]
        require(all(g.get(k)==o[k] and integer(g.get(k)) for k in ('issue','start','end')),'pinned issue/window')
        return o
    def _log(self,id,phase,exc,evidence):
        self.db.execute('INSERT INTO rejections(forecast_id,phase,reason,evidence) VALUES (?,?,?,?)',(str(id),phase,str(exc),evidence))
    def register(self,id,g,inputs):
        try:
            o=self._opportunity(g)
            require(isinstance(inputs,list),'input list')
            ids=[x.get('inputId') for x in inputs]
            require(ids==o['inputIds'],'input identity/order')
            for x in inputs:
                require(isinstance(x.get('contentHash'),str) and re.fullmatch('[0-9a-f]{64}',x['contentHash']) is not None,'input hash')
                require(x==self.a['inputs'][x['inputId']],'input manifest mismatch')
            super().register(id,g,inputs)
        except (ValueError,sqlite3.IntegrityError) as e:
            self._log(id,'register',e,digest({'forecast':g,'inputs':inputs})); raise
    def evaluate(self,id,rows,receipt,now):
        evidence=digest({'receipt':receipt,'rows':rows,'now':now})
        self.db.execute('BEGIN IMMEDIATE')
        self.db.execute('SAVEPOINT attempt')
        try:
            found=self.db.execute('SELECT body FROM forecasts WHERE id=?',(id,)).fetchone(); require(found,'unknown forecast')
            require(not self.db.execute('SELECT 1 FROM scores WHERE id=?',(id,)).fetchone(),'already scored')
            g=json.loads(found[0]); self._opportunity(g)
            b=receipt['body']; key=self._trust.get(b.get('issuer'))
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
            scope=digest({k:b[k] for k in ('authority','contract','session','start','end','stream')})
            payload=digest({k:b[k] for k in ('digest','count','first','last')})
            existing=self.db.execute('SELECT payload FROM coverage WHERE scope=?',(scope,)).fetchone()
            require(existing is None or existing[0]==payload,'conflicting coverage')
            if existing is None: self.db.execute('INSERT INTO coverage VALUES (?,?)',(scope,payload))
            prices=[r['p'] for r in rows]; target=g['target']; top=g['side']=='top'; extreme=(max if top else min)(prices)
            hit=prices.index(target) if target in prices else None
            result={'error':abs(extreme-target),'exact':extreme==target,'touch':hit is not None,'adverse':None if hit is None else max([0]+[(p-target)*(1 if top else -1) for p in prices[hit:]])}
            self.db.execute('INSERT INTO scores VALUES (?,?,?)',(id,digest(b),encode(result).decode()))
            self.db.execute('RELEASE attempt'); self.db.execute('COMMIT'); return result
        except (ValueError,KeyError,TypeError,sqlite3.IntegrityError) as e:
            try:
                self.db.execute('ROLLBACK TO attempt'); self.db.execute('RELEASE attempt')
                self._log(id,'evaluate',e,evidence); self.db.execute('COMMIT')
            except BaseException:
                if self.db.in_transaction: self.db.execute('ROLLBACK')
                raise
            raise
        except BaseException:
            if self.db.in_transaction: self.db.execute('ROLLBACK')
            raise
