"""Interval solver from P0/corner.py, without any solution data."""
from bisect import bisect_left
# State = size, number of optima, intersection, union and at most 32 example masks.
# Route IDs in each set are stored as bits. Subproblems joined below have disjoint IDs.
def choose(a,b):
    if a[0]!=b[0]:
        return max(a,b)
    return (a[0],a[1]+b[1],a[2]&b[2],a[3]|b[3],(a[4]+b[4])[:32])


def plus(a,b):
    samples = tuple(x|y for x in a[4] for y in b[4])[:32]
    return (a[0]+b[0],a[1]*b[1],a[2]|b[2],a[3]|b[3],samples)


def singleton(i):
    return (1,1,1<<i,1<<i,(1<<i,))


def best(edges):
    """Right-endpoint sweep, with precomputed optimal interiors. O(n²) time, O(n) states."""
    order = sorted((b,a,i) for i,(a,b) in edges.items())
    rights = [b for b,a,i in order]
    before = {i:bisect_left(rights,a) for b,a,i in order}
    position = {i:j for j,(b,a,i) in enumerate(order)}
    empty = (0,1,0,0,(0,))
    inside = {}
    # For each left boundary, solve only up to the matching right boundary.
    # Chords whose left endpoints are further right already have interior solutions.
    for limit,k in sorted([(a,i) for b,a,i in order],reverse=True)+[(-1,None)]:
        dp = [empty]
        for j in range(position.get(k,len(order))):
            b,a,i = order[j]
            d = dp[-1]
            if a>limit:
                d = choose(d,plus(dp[before[i]],inside[i]))
            dp.append(d)
        if k is None:
            return dp[-1]
        inside[k] = plus(singleton(k),dp[-1])


def ids(mask):
    return [i for i in range(1,1025) if mask>>i&1]

