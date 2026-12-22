"""Simulated f01-f10 benchmark: entry encode() vs reference methods.

Case shapes follow the published hidden-test descriptions (sizes, run
counts, alphabets, digit-boundary runs); exact bytes are seeded locally.
Timing: interleaved rounds, process CPU time, median per case.
"""
import os, random, statistics, string, subprocess, sys, time
from itertools import groupby
from solution import encode

random.seed(20261222)

def runs_input(nruns, alphabet, lenfn):
    out, prev = [], None
    for _ in range(nruns):
        c = random.choice(alphabet)
        while c == prev:
            c = random.choice(alphabet)
        prev = c
        out.append(c * lenfn())
    return "".join(out).encode()

def geom(cap, p):
    def f():
        x = 1
        while x < cap and random.random() < p:
            x += 1
        return x
    return f

cases = {}
cases["f01_single"] = b"g"
cases["f02_single_run"] = b"f" * 900_000
cases["f03_alt205k"] = b"wj" * 102_500
cases["f04_alpha200k"] = (b"uvwxyzabcdefghijklmnopqrst" * 8000)[:200_000]
cases["f05_ab378k"] = "".join(random.choices("ab", k=378_000)).encode()
cases["f06_az212k"] = "".join(random.choices(string.ascii_lowercase, k=212_000)).encode()
# f07: 197k short runs 1-4 + 60 long runs 100-54068, total ~900k
parts, prev = [], None
longs = [random.randint(100, 12000) for _ in range(59)] + [54_068]
for i in range(197_000):
    c = random.choice(string.ascii_lowercase)
    while c == prev:
        c = random.choice(string.ascii_lowercase)
    prev = c
    parts.append(c * random.randint(1, 4))
    if i % 3283 == 0 and longs:
        parts.append(random.choice(string.ascii_lowercase) * longs.pop())
cases["f07_mixed900k"] = "".join(parts).encode()
# f08: 186k short runs 1-8 + digit-boundary runs, ends on run of 10
parts, prev = [], None
special = [9, 10, 99, 100, 999, 1000, 9999, 10000, 99999, 100000,
           8, 11, 98, 101, 998, 1001, 9998, 10001]
for i in range(186_000):
    c = random.choice(string.ascii_lowercase)
    while c == prev:
        c = random.choice(string.ascii_lowercase)
    prev = c
    parts.append(c * geom(8, 0.72)())
    if i % 11000 == 0 and special:
        parts.append("q" * special.pop())
parts.append("z" * 10)
cases["f08_digitbound"] = "".join(parts).encode()
cases["f09_abc188kruns"] = runs_input(188_000, "abc", geom(10, 0.73))
cases["f10_xyz196kruns"] = runs_input(196_500, "xyz", geom(17, 0.5))

def groupby_ref(d):
    return b"".join(bytes((c,)) + str(len(list(g))).encode()
                    for c, g in groupby(d))

def plain_loop(d):
    out, prev, cnt = [], d[0], 1
    for ch in d[1:]:
        if ch == prev:
            cnt += 1
        else:
            out.append(bytes((prev,)) + str(cnt).encode())
            prev, cnt = ch, 1
    out.append(bytes((prev,)) + str(cnt).encode())
    return b"".join(out)

methods = {"entry": lambda d: encode(d + b"\n"),
           "groupby_ref": groupby_ref,
           "plain_loop": plain_loop}
for name, d in cases.items():
    exp = plain_loop(d)
    for mn, fn in methods.items():
        assert fn(d) == exp, (name, mn)
print("all methods agree on all simulated cases")
for name, d in cases.items():
    print(f"{name:18s} letters={len(d)}")

ROUNDS = 5
times = {mn: {name: [] for name in cases} for mn in methods}
for r in range(ROUNDS):
    for name, d in cases.items():
        for mn, fn in methods.items():
            t0 = time.process_time()
            fn(d)
            times[mn][name].append((time.process_time() - t0) * 1000)

print(f"\nmedian CPU ms over {ROUNDS} interleaved rounds")
totals = {mn: 0.0 for mn in methods}
for name in cases:
    row = []
    for mn in methods:
        med = statistics.median(times[mn][name])
        totals[mn] += med
        row.append(f"{mn}={med:7.2f}")
    print(f"{name:18s} " + "  ".join(row))
print("TOTAL median-sum ms: " + "  ".join(f"{mn}={totals[mn]:.1f}" for mn in methods))

# End-to-end: fresh interpreter per case via MAKEFUN_* dirs (new main only)
here = os.path.dirname(os.path.abspath(__file__))
tmp_in, tmp_out = os.path.join(here, "_bench_in"), os.path.join(here, "_bench_out")
os.makedirs(tmp_in, exist_ok=True); os.makedirs(tmp_out, exist_ok=True)
env = dict(os.environ, MAKEFUN_INPUT_DIR=tmp_in, MAKEFUN_OUTPUT_DIR=tmp_out)
e2e_total = 0.0
ok = True
for name, d in cases.items():
    with open(os.path.join(tmp_in, "case.in"), "wb") as f:
        f.write(d + b"\n")
    runs = []
    for _ in range(3):
        t0 = time.perf_counter()
        p = subprocess.run([sys.executable, "-P", "-s", os.path.join(here, "main.py")],
                           env=env, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        runs.append((time.perf_counter() - t0) * 1000)
        if p.returncode != 0:
            ok = False
            print("e2e failed", name, p.stderr.decode()[:300])
            break
    if ok:
        got = open(os.path.join(tmp_out, "case.out"), "rb").read().strip()
        assert got == plain_loop(d), name
        med = statistics.median(runs)
        e2e_total += med
        print(f"e2e {name:18s} median {med:7.2f} ms (incl. interpreter start)")
if ok:
    print(f"e2e TOTAL median-sum {e2e_total:.1f} ms")
