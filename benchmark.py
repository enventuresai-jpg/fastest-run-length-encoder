import re, time, random, string
from itertools import groupby

random.seed(1)
cases = {
    "random_1m": "".join(random.choices(string.ascii_lowercase, k=1_000_000)),
    "long_runs": "".join(c * 1000 for c in string.ascii_lowercase * 40),
    "mixed_runs": "".join(random.choice(string.ascii_lowercase) * random.randint(1, 20) for _ in range(50000)),
    "alternating": "ab" * 500000,
    "single_run": "z" * 1_000_000,
    "short": "aaabbc",
}

pat = re.compile(r"(.)\1*")

def v_regex(s):
    return "".join(f"{m.group(1)}{m.end()-m.start()}" for m in pat.finditer(s))

def v_regex_len(s):
    return "".join(c + str(len(m.group())) for m in pat.finditer(s) for c in m.group(1))

def v_groupby(s):
    return "".join(f"{c}{sum(1 for _ in g)}" for c, g in groupby(s))

def v_groupby_len(s):
    return "".join(c + str(len(list(g))) for c, g in groupby(s))

def v_manual(s):
    out = []
    prev = s[0]; n = 1
    for c in s[1:]:
        if c == prev:
            n += 1
        else:
            out.append(prev); out.append(str(n)); prev = c; n = 1
    out.append(prev); out.append(str(n))
    return "".join(out)

def v_bytes_regex(b):
    return b"".join(bytes((m.group(1)[0],)) + str(m.end()-m.start()).encode() for m in re.finditer(rb"(.)\1*", b))

variants = {"regex": v_regex, "regex_len": v_regex_len, "groupby": v_groupby, "groupby_len": v_groupby_len, "manual": v_manual}

for name, s in cases.items():
    expected = v_manual(s) if s else ""
    print(f"\n{name} len={len(s)}")
    for vn, fn in variants.items():
        assert fn(s) == expected, (vn, name)
        reps = 20 if len(s) > 10000 else 2000
        t0 = time.perf_counter()
        for _ in range(reps):
            fn(s)
        dt = (time.perf_counter() - t0) / reps * 1000
        print(f"  {vn:14s} {dt:9.3f} ms/run")
    b = s.encode()
    assert v_bytes_regex(b).decode() == expected
    reps = 20 if len(s) > 10000 else 2000
    t0 = time.perf_counter()
    for _ in range(reps):
        v_bytes_regex(b)
    print(f"  {'bytes_regex':14s} {(time.perf_counter()-t0)/reps*1000:9.3f} ms/run")
print("\nAll variants agree on all cases.")
