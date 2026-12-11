from fractions import Fraction as F
from math import comb,prod
def clog(n):return (n-1).bit_length()

def qrate(e):
    x = e / 2
    term = F(1)
    s = term
    for i in range(1, 49):
        term *= x / i
        s += term
    return (F(int(s * 2 ** 24), 2 ** 24), s)

def profile(n, k, e, r):
    N = comb(n, k)
    M = prod(range(n - k + 1, n + 1))
    J = n * k + 1
    q = clog(M)
    g = F(1, 4096)
    b = clog(16 * 4096 * N * (J + 2))
    br = b + q
    bu = clog(N) + 12
    L = (F(4 * (b + q), 1) / e).__ceil__()
    a, d = (r.numerator, r.denominator)
    assert a ** L >= d ** L * 2 ** (b + q)
    delta = F(J + 2, 2 ** b)
    R = r * r
    u = F(1, 2 * N)
    load = (1 - g) * (1 + R) * delta / (g * (R - 1) * u)
    assert load <= 1 and R >= F(3, 2)
    rem = 2 ** bu % N
    modtv = F(rem * (N - rem), N * 2 ** bu)
    assert modtv <= F(1, 4 * 4096)
    return dict(n=n, K=k, eps=str(e), N=N, M=M, J=J, b=b, br=br, bu=bu, L=L, delta=delta, repair_load=load, modtv=modtv, random_bits=12 + b + br + bu)
