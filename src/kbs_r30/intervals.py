from fractions import Fraction as F

def ceilshift(x, s):
    if s <= 0:
        return x << -s
    if s >= x.bit_length():
        return int(x > 0)
    return (x >> s) + int(x >> s << s != x)

def norm(lo, hi, e, P):
    s = max(0, hi.bit_length() - P)
    return (lo >> s, ceilshift(hi, s), e + s)

def integer(x, P):
    return norm(x, x, 0, P)

def ratio(a, b, P):
    s = P + b.bit_length() - a.bit_length()
    if s >= 0:
        a <<= s
    else:
        b <<= -s
    l, r = divmod(a, b)
    return norm(l, l + bool(r), -s, P)

def mul(a, b, P):
    return norm(a[0] * b[0], a[1] * b[1], a[2] + b[2], P)

def add(a, b, P):
    if not a[1]:
        return b
    if not b[1]:
        return a
    e = max(a[2], b[2])
    s = e - a[2]
    t = e - b[2]
    return norm((a[0] >> s) + (b[0] >> t), ceilshift(a[1], s) + ceilshift(b[1], t), e, P)

def le(a, e, b, f):
    if not a:
        return True
    if not b:
        return False
    x = a.bit_length() + e
    y = b.bit_length() + f
    if x != y:
        return x < y
    return a << e - f <= b if e >= f else a <= b << f - e

def enclosed(x, a):
    return F(a[0]) * F(2) ** a[2] <= x <= F(a[1]) * F(2) ** a[2]

def table(w, K, P):
    n = len(w)
    z = (0, 0, 0)
    one = (1, 1, 0)
    D = [[one] + [z] * K for _ in range(n + 1)]
    ws = [integer(x, P) for x in w]
    for i, a in enumerate(ws, 1):
        for r in range(1, min(i, K) + 1):
            D[i][r] = add(D[i - 1][r], mul(a, D[i - 1][r - 1], P), P)
    return (ws, D)
