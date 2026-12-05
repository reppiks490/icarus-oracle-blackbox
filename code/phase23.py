"""ASCENSION Phase XXIII: point-in-time peer valuation and candidate geometry.
Research-only baselines; neither proprietary formulas nor trade signals.
"""
from dataclasses import dataclass
from datetime import datetime,timedelta
from fractions import Fraction as F
from decimal import Decimal,localcontext
from math import gcd
from phase22 import peer_value

SYMBOLS=('NQ','ES','YM','RTY')

def _aware(t):
    if not isinstance(t,datetime) or t.tzinfo is None or t.utcoffset() is None:
        raise ValueError('timezone-aware timestamp required')

def _contract_valid(symbol,contract):
    return isinstance(contract,str) and bool(contract) and contract!=symbol and not contract.endswith(('!','=F'))

@dataclass(frozen=True)
class Quote:
    symbol:str
    contract:str
    price:F
    observed:datetime
    available:datetime
    source:str
    def __post_init__(self):
        _aware(self.observed);_aware(self.available)
        object.__setattr__(self,'price',F(str(self.price)))
        if self.symbol not in SYMBOLS or not _contract_valid(self.symbol,self.contract) or not self.source or self.price<=0 or self.available<self.observed:
            raise ValueError('invalid quote, chronology or contract')

@dataclass(frozen=True)
class Valuation:
    fair:F
    actual:F
    residual:F
    reference:tuple
    current:tuple

def _snapshot(rows,cutoff,contracts,max_age,max_skew):
    selected=[]
    for symbol in SYMBOLS:
        eligible=[q for q in rows if q.symbol==symbol and q.contract==contracts[symbol] and q.available<=cutoff and timedelta(0)<=cutoff-q.observed<=max_age]
        if not eligible:return None
        newest=max(q.observed for q in eligible)
        top=[q for q in eligible if q.observed==newest]
        if len({q.price for q in top})!=1:return None
        selected.append(min(top,key=lambda q:(q.available,q.source)))
    times=[q.observed for q in selected]
    return tuple(selected) if max(times)-min(times)<=max_skew else None

def causal_peer_value(rows,reference_time,issue_time,contracts,max_age,max_skew):
    """Freeze both four-contract snapshots at their own as-of cutoffs.

    Abstain on missing, stale, conflicting or excessively asynchronous data.
    `max_age` and `max_skew` must be fixed before evaluation. The caller must
    verify data-source authenticity, instrument identity and coverage.
    """
    _aware(reference_time);_aware(issue_time)
    if reference_time>=issue_time or set(contracts)!=set(SYMBOLS) or any(not _contract_valid(s,c) for s,c in contracts.items()) or not isinstance(max_age,timedelta) or not isinstance(max_skew,timedelta) or min(max_age,max_skew)<timedelta(0):
        raise ValueError('invalid as-of policy')
    rows=tuple(rows)
    reference=_snapshot(rows,reference_time,contracts,max_age,max_skew)
    current=_snapshot(rows,issue_time,contracts,max_age,max_skew)
    if reference is None or current is None:return None
    fair=peer_value(reference[0].price,{s:(r.price,c.price) for s,r,c in zip(SYMBOLS[1:],reference[1:],current[1:])})
    actual=current[0].price
    return Valuation(fair,actual,actual-fair,reference,current)

def chord_level(anchor,scale,angle):
    """Linear extrapolation of half the first 45-degree Gann chord.
    This September-specific retrospective candidate is not a recovered rule.
    """
    a,s,t=map(lambda x:F(str(x)),(anchor,scale,angle))
    if min(a,s)<=0:raise ValueError('positive anchor and scale required')
    with localcontext() as ctx:
        ctx.prec=50
        dec=lambda x:Decimal(x.numerator)/Decimal(x.denominator)
        ad,sd,td=map(dec,(a,s,t))
        step=(sd*((ad/sd).sqrt()+Decimal('0.25'))**2-ad)/2
        return F(round((ad+step*td/45)*4),4)

def shared_directions(first,second):
    """Coincident directions for aligned equal angular subdivisions."""
    if any(type(n) is not int or n<=0 for n in (first,second)):raise ValueError('positive integer subdivisions required')
    return gcd(first,second)
