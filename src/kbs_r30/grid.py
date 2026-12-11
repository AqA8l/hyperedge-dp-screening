from fractions import Fraction as F
from intervals import le

def fracbound(a, b):
    e = a[2] - b[2]
    scale = F(2) ** e
    return (F(a[0], b[1]) * scale, F(a[1], b[0]) * scale)

def threshold(a, d, b):
    if not a[1]:
        return (0, True)
    Q = 1 << b
    u = a[0]
    v = d[1]
    e = a[2] - d[2] + b
    if e >= 0:
        t = (u << e) // v
    elif -e >= u.bit_length():
        t = 0
    else:
        t = u // (v << -e)
    t = max(0, min(Q, t))
    return (t, le(Q * a[1], a[2], (t + 2) * d[0], d[2]))

def uniform_bound(n, L, b, P):
    C = n * (2 * L + 4) + 2 * (1 << L) + 8
    rho = F(16, 1 << P)
    tau = C * rho
    assert tau <= F(1, 4) and 8 * tau <= F(1, 1 << b)
    return (C, tau)
