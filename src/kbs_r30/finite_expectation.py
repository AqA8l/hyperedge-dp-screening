from fractions import Fraction as F
import math
import intervals,grid
I=vars(intervals)
G=vars(grid)
S=1<<100
gamma=F(1,4096)

def finite_marginal(w, c):
    n, K, b, p = [c[k] for k in ['n', 'K', 'b', 'p']]
    M = 1 << b
    ws, P = I['table'](w, K, p)
    mass = [0] * (K + 1)
    mass[K] = S
    pi = [0] * n
    checks = 0
    bound = 0
    for i in range(n, 0, -1):
        new = [0] * (K + 1)
        lost_before = S - sum(mass)
        for r in range(max(0, K - (n - i)), min(i, K) + 1):
            if r == 0:
                t = 0
            elif r == i:
                t = M
            else:
                t, ok = G['threshold'](I['mul'](ws[i - 1], P[i - 1][r - 1], p), P[i][r], b)
                assert ok
                checks += 1
            u = mass[r]
            take = u * t // M
            skip = u * (M - t) // M
            if r:
                new[r - 1] += take
            else:
                assert take == 0
            new[r] += skip
            pi[i - 1] += take
        assert sum(new) <= sum(mass) and S - sum(new) <= lost_before + min(i, K) + 1
        assert not any((new[r] for r in range(i, K + 1)))
        mass = new
    lost = S - mass[0]
    assert sum(mass) == mass[0] and 0 <= lost <= n * (K + 1)
    assert K * (S - lost) <= sum(pi) <= K * S
    lo = [F(x, S) for x in pi]
    hi = [min(F(1), F(x + lost, S)) for x in pi]
    assert sum(lo) <= K <= sum(hi)
    return (lo, hi, lost, checks)

def prefix_counts(n, K, Rnk):
    """Inclusion counts among first Rnk lexicographic K-subsets, no rank enumeration."""
    N = math.comb(n, K)
    assert 0 <= Rnk <= N
    if Rnk == N:
        return [math.comb(n - 1, K - 1)] * n
    counts = [0] * n
    diff = [0] * (n + 1)
    pre = []
    start = 0
    left = Rnk
    for r in range(K, 0, -1):
        if left == 0:
            break
        for i in range(start, n - r + 1):
            block = math.comb(n - i - 1, r - 1)
            if left < block:
                pre.append(i)
                start = i + 1
                break
            for v in pre:
                counts[v] += block
            counts[i] += block
            if r > 1:
                diff[i + 1] += math.comb(n - i - 2, r - 2)
            left -= block
            if left == 0:
                break
        else:
            raise AssertionError('prefix range')
    assert left == 0
    acc = 0
    for v in range(n):
        acc += diff[v]
        counts[v] += acc
    assert sum(counts) == Rnk * K and all((0 <= x <= Rnk for x in counts))
    return counts

def blanket_marginal(n, K, bu):
    N = math.comb(n, K)
    V = 1 << bu
    d, r = divmod(V, N)
    p = prefix_counts(n, K, r)
    c = d * math.comb(n - 1, K - 1)
    out = [F(c + x, V) for x in p]
    assert sum(out) == K
    return out

def combine(lo, hi, bl):
    return ([(1 - gamma) * x + gamma * z for x, z in zip(lo, bl)], [(1 - gamma) * y + gamma * z for y, z in zip(hi, bl)])

def evaluate(lo, hi, y, K):
    assert len(lo) == len(hi) == len(y) and sum(lo) <= K <= sum(hi)

    def extreme(reverse):
        p = list(lo)
        remain = F(K) - sum(p)
        for i in sorted(range(len(y)), key=lambda j: y[j], reverse=reverse):
            a = min(remain, hi[i] - p[i])
            p[i] += a
            remain -= a
            if remain == 0:
                break
        assert remain == 0
        return sum((a * b for a, b in zip(p, y)))
    return (extreme(False), extreme(True))
