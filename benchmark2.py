import time, random, string
from itertools import groupby
random.seed(1)
cases = {
    "random_200k": "".join(random.choices(string.ascii_lowercase, k=200000)),
    "long_runs": "".join(c*1000 for c in string.ascii_lowercase*8),
    "mixed": "".join(random.choice(string.ascii_lowercase)*random.randint(1,20) for _ in range(10000)),
    "alternating": "ab"*100000,
    "single": "z"*200000,
    "runs_of_3": "".join(c*3 for c in (string.ascii_lowercase*3000))[:200000],
}

def manual(s):
    out=[]; prev=s[0]; n=1
    for c in s[1:]:
        if c==prev: n+=1
        else: out.append(prev); out.append(str(n)); prev=c; n=1
    out.append(prev); out.append(str(n)); return "".join(out)

def manual_fast(s):
    out=[]; ap=out.append; prev=s[0]; n=1
    for c in s[1:]:
        if c==prev: n+=1
        else:
            ap(prev); ap('1' if n==1 else str(n)); prev=c; n=1
    ap(prev); ap('1' if n==1 else str(n)); return "".join(out)

def manual_concat(s):
    out=[]; ap=out.append; prev=s[0]; n=1
    for c in s[1:]:
        if c==prev: n+=1
        else: ap(prev+('1' if n==1 else str(n))); prev=c; n=1
    ap(prev+('1' if n==1 else str(n))); return "".join(out)

def groupby_len(s):
    return "".join(c+str(len(list(g))) for c,g in groupby(s))

def hybrid(s):
    # sample first 2048 chars: if avg run >= ~8, groupby wins; else manual
    sample=s[:256]
    runs=1+sum(a!=b for a,b in zip(sample, sample[1:]))
    if len(sample)/runs >= 8:
        return groupby_len(s)
    return manual_fast(s)

variants={"manual":manual,"manual_fast":manual_fast,"manual_concat":manual_concat,"groupby_len":groupby_len,"hybrid":hybrid}
for name,s in cases.items():
    exp=manual(s); print(f"\n{name} len={len(s)}")
    for vn,fn in variants.items():
        assert fn(s)==exp,(vn,name)
        reps=10; t0=time.perf_counter()
        for _ in range(reps): fn(s)
        print(f"  {vn:14s} {(time.perf_counter()-t0)/reps*1000:8.2f} ms")
print("ok")
