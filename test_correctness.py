"""Correctness checks for encode() vs an independent reference."""
import itertools, random, string
from solution import encode

checks = 0
def ref(d):
    # strip LF/CRLF like the rules say, then count runs byte by byte
    if d.endswith(b"\r\n"): d = d[:-2]
    elif d.endswith(b"\n"): d = d[:-1]
    if not d: return b""
    out, prev, cnt = [], d[0], 1
    for ch in d[1:]:
        if ch == prev: cnt += 1
        else:
            out.append(bytes((prev,)) + str(cnt).encode()); prev, cnt = ch, 1
    out.append(bytes((prev,)) + str(cnt).encode())
    return b"".join(out)

def check(d):
    global checks
    checks += 1
    got, exp = encode(d), ref(d)
    assert got == exp, (d[:80], len(d), got[:80], exp[:80])

# exhaustive short strings, with each line ending
for alphabet, maxlen in ((b"ab", 10), (b"abc", 7)):
    for length in range(maxlen + 1):
        for tup in itertools.product(alphabet, repeat=length):
            d = bytes(tup)
            check(d); check(d + b"\n"); check(d + b"\r\n")
# edge cases: empty, single, digit boundaries, huge runs, in context
for d in [b"", b"\n", b"\r\n", b"g", b"g\n", b"aaabbc\n", b"abcd\n",
          b"z" * 10 + b"\n", b"f" * 900_000 + b"\n"]:
    check(d)
for k in [1,2,8,9,10,11,15,16,17,18,99,100,101,255,256,999,1000,1001,
          9999,10000,99999,100000,900000]:
    check(b"a" * k + b"\n")
    check(b"b" + b"a" * k + b"c" * 3 + b"\n")          # long run mid-string
    check(b"ab" * 3000 + b"a" * k + b"ba" * 3000 + b"\n")  # SWAR + patch
    check(b"a" * k + b"b" * k + b"a" * k + b"\n")
# runs straddling the 4096 SWAR threshold and block boundaries
for total in [4094, 4095, 4096, 4097, 8192, 65536]:
    check(b"ab" * (total // 2) + b"\n")
    check(b"a" * (total - 1) + b"b\n")
    check((b"a" * 17 + b"b" * 3) * (total // 20 + 1) + b"\n")
# many long runs: exercises the >8192 fixup fallback
check((b"a" * 17 + b"b" * 17) * 6000 + b"\n")
check((b"a" * 100 + b"b" * 100) * 4500 + b"\n")
check((b"a" * 11 + b"b" * 16 + b"c" * 10) * 5000 + b"\n")
# randomized: varied alphabets, run-length distributions, sizes
random.seed(99)
for trial in range(3000):
    alphabet = random.choice(["ab", "abc", "xyz", string.ascii_lowercase])
    style = random.randrange(4)
    if style == 0:
        d = "".join(random.choices(alphabet, k=random.randint(0, 300)))
    elif style == 1:
        parts, prev = [], None
        for _ in range(random.randint(0, 200)):
            c = random.choice(alphabet)
            while c == prev: c = random.choice(alphabet)
            prev = c
            parts.append(c * random.choice([1,2,3,9,10,11,16,17,18,50,100]))
        d = "".join(parts)
    elif style == 2:  # large, crosses SWAR threshold
        d = "".join(random.choices(alphabet, k=random.randint(4000, 30000)))
    else:  # large run-built, incl. long runs among short
        parts, prev = [], None
        for _ in range(random.randint(1000, 6000)):
            c = random.choice(alphabet)
            while c == prev: c = random.choice(alphabet)
            prev = c
            parts.append(c * random.choice([1,1,2,3,4,8,10,17,100,1000]))
        d = "".join(parts)
    check(d.encode() + random.choice([b"", b"\n", b"\r\n"]))
print(f"all {checks} correctness checks passed")
