from fractions import Fraction as F
from functools import lru_cache
Q=2**48

@lru_cache(None)
def rval(eps):
    term = F(1)
    s = term
    for i in range(1, 101):
        term *= F(eps, i)
        s += term
    nxt = term * F(eps, 101)
    upper = s + nxt / (1 - F(eps, 102))
    lo = s * Q
    hi = upper * Q
    assert lo.numerator // lo.denominator == hi.numerator // hi.denominator
    return F(lo.numerator // lo.denominator, Q)

@lru_cache(None)
def root_grid(R, a, ceil=False):
    a = F(a)
    t = R ** a.numerator
    d = a.denominator
    rhs = t.numerator * Q ** d
    den = t.denominator
    lo = 0
    hi = Q * max(1, (t.numerator + t.denominator - 1) // t.denominator) + 1 if d == 1 else Q * max(1, (R.numerator + R.denominator - 1) // R.denominator) + 1
    assert -1 <= a <= 1 and hi ** d * den > rhs
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** d * den <= rhs:
            lo = mid
        else:
            hi = mid
    assert lo ** d * den <= rhs < (lo + 1) ** d * den
    return F(lo + int(ceil and lo ** d * den != rhs), Q)

def nodeints(n, E, base, extra=()):
    w = [1] * n
    d = [0] * n
    for e, u in [(e, base[len(e)]) for e in E if len(e) in base] + list(extra):
        a = u.numerator
        b = u.denominator.bit_length() - 1
        assert u.denominator == 1 << b
        for v in e:
            w[v] *= a
            d[v] += b
    D = max(d)
    w = [a << D - b for a, b in zip(w, d)]
    g = 0
    from math import gcd
    for a in w:
        g = gcd(g, a)
    return [a // g for a in w]
