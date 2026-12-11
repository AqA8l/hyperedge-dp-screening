from fractions import Fraction as F
import math
from roots import rval,root_grid,nodeints
from grid import uniform_bound
G=F(1,4096)
D=F(1,2**23)
RES=1-F(1,2**20)

def a(k, B):
    return F(1, 2) if B == 2 else F(k - 2, (B - 2) * k)

def cap(n, K, B):
    return max((a(k, B) * min(k, K, n - K, n - k) for k in range(2, B + 1)), default=F(0))

def setup(n, K, B, eps, E):
    N = math.comb(n, K)
    R = rval(eps)
    R0 = RES * R
    assert R0 > 1 and R0 + (R0 + 1) * D <= R
    b = 0
    while (1 - G) * F(2 * n, 1 << b) > D * G / (2 * N):
        b += 1
    bu = (N - 1).bit_length() + 12
    P = max(320, b + 64)
    uniform_bound(n, 0, b, P)
    C = cap(n, K, B)
    base = {}
    for k in range(2, B + 1):
        d = min(k, K, n - K, n - k)
        v = a(k, B)
        base[k] = root_grid(R0, v / C) if d and C and v else F(1)
        assert base[k] >= 1 and base[k] ** d <= R0
    return dict(n=n, K=K, B=B, eps=eps, N=N, R=R, R0=R0, b=b, bu=bu, P=P, C=C, w=nodeints(n, E, base))
