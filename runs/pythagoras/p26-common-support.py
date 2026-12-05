from fractions import Fraction
S=40
LO,HI=980,1100
A,B=1000,987
def grid(a,lo=LO,hi=HI):
    return tuple(x for x in range(lo,hi+1) if (x-a)%S==0)
def score(g,y):
    if not g or not y: raise ValueError('empty')
    return Fraction(sum(min(abs(x-t) for x in g) for t in y),len(y))
def paired(a,b,y):
    return tuple(score(grid(a+p),y)-score(grid(b+p),y) for p in range(S))
y=(1000,1040,1080)
assert grid(A)==y
assert grid(B)==(987,1027,1067)
assert grid(A-40)==grid(A)
assert score(grid(A),y)==0
assert score(grid(B),y)==13
assert score(grid(A),(987,1027,1067))==13
assert score(grid(B),(987,1027,1067))==0
assert len({grid(A+p) for p in range(S)})==40
assert {grid(A+p) for p in range(S)}=={grid(B+p) for p in range(S)}
d=paired(A,B,y)
assert sum(d)==0
assert d[0]==-13
assert any(v>0 for v in d)
assert len(grid(980))==4 and len(grid(981))==3
# Half-open support of exactly three periods eliminates count imbalance.
def half(a): return grid(a,980,1099)
assert all(len(half(A+p))==3 for p in range(S))
assert {half(A+p) for p in range(S)}=={half(B+p) for p in range(S)}
assert grid(A,980,1099)==grid(A-40,980,1099)
print('16 assertions passed; synthetic only')
print('paired phase wins A/B/ties:',sum(v<0 for v in d),sum(v>0 for v in d),sum(v==0 for v in d))
print('closed support density counts:',{n:sum(len(grid(A+p))==n for p in range(S)) for n in (3,4)})
print('half-open support density:',{len(half(A+p)) for p in range(S)})
print('mean paired difference:',sum(d)/S)
