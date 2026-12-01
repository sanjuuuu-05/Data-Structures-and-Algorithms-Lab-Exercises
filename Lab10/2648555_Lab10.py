"""
LAB EXERCISE 10 - Travelling Salesman Problem (Held-Karp Dynamic Programming)
Programme: MSc AIML | Christ (Deemed to be University)

STATE
    dp[mask][i] = minimum cost of a path that starts at location 0, visits
                  exactly the locations whose bits are set in `mask`
                  (bit 0 is always set), and ends at location i (i in mask).

BASE CASE
    dp[1][0] = 0                      (mask = 0b...001: only the warehouse)
    every other dp[mask][i] = INF initially

RECURRENCE
    dp[mask][i] = min over j in (mask without i), j != i of
                      dp[mask ^ (1 << i)][j] + cost[j][i]
    parent[mask][i] = the j that achieved the minimum

ANSWER
    full = (1 << n) - 1
    best = min over i = 1..n-1 of  dp[full][i] + cost[i][0]
    The route is rebuilt by walking parent[][] backwards from the best i.

COMPLEXITY
    Time  : O(n^2 * 2^n)   -> 2^n masks x n end-points x n predecessors
    Space : O(n * 2^n)     -> dp table and parent table

"""
import sys
import time
import random
from itertools import permutations

INF = float("inf")


def held_karp(cost):
    """Bottom-up (tabulation) Held-Karp. Returns (min_cost, route)."""
    n = len(cost)
    if n == 1:
        return 0, [0, 0]
    size = 1 << n
    dp = [[INF] * n for _ in range(size)]
    parent = [[-1] * n for _ in range(size)]
    dp[1][0] = 0                                   # base case

    for mask in range(1, size):
        if not (mask & 1):                         # must contain warehouse
            continue
        for i in range(n):
            if not (mask >> i) & 1 or dp[mask][i] == INF:
                continue
            for j in range(n):                     # extend path to new city j
                if (mask >> j) & 1:
                    continue
                nmask = mask | (1 << j)
                cand = dp[mask][i] + cost[i][j]
                if cand < dp[nmask][j]:
                    dp[nmask][j] = cand
                    parent[nmask][j] = i

    full = size - 1
    best, last = INF, -1
    for i in range(1, n):                          # close the tour
        total = dp[full][i] + cost[i][0]
        if total <= best:
            best, last = total, i

    route, mask, cur = [0], full, last             # reconstruct route
    path = []
    while cur != 0:
        path.append(cur)
        prev = parent[mask][cur]
        mask ^= 1 << cur
        cur = prev
    route += path[::-1] + [0]
    return best, route


def brute_force(cost):
    """Try every permutation of locations 1..n-1.  O(n!)."""
    n = len(cost)
    best, best_route = INF, None
    for perm in permutations(range(1, n)):
        d, prev = 0, 0
        for c in perm:
            d += cost[prev][c]
            prev = c
        d += cost[prev][0]
        if d < best:
            best, best_route = d, [0, *perm, 0]
    return best, best_route


def nearest_neighbour(cost):
    """Greedy heuristic (self-learning part 3). O(n^2)."""
    n = len(cost)
    seen, route, cur, total = {0}, [0], 0, 0
    while len(seen) < n:
        nxt = min((j for j in range(n) if j not in seen), key=lambda j: cost[cur][j])
        total += cost[cur][nxt]; seen.add(nxt); route.append(nxt); cur = nxt
    return total + cost[cur][0], route + [0]


def fmt(route):
    return " -> ".join(map(str, route))


def read_input():
    data = sys.stdin.read().split()
    n = int(data[0])
    vals = list(map(int, data[1:1 + n * n]))
    return [vals[r * n:(r + 1) * n] for r in range(n)]


def route_cost(cost, route):
    return sum(cost[a][b] for a, b in zip(route, route[1:]))


# ------------------------------------------------------------------ tests --
SAMPLE_1 = [[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]]
SAMPLE_2 = [[0, 12, 29, 22, 13], [12, 0, 19, 3, 25], [29, 19, 0, 21, 23],
            [22, 3, 21, 0, 4], [13, 25, 23, 4, 0]]
# own test, n = 9 (symmetric; location 6 is deliberately far from everything)
OWN_9 = [[0, 29, 20, 21, 16, 31, 100, 12, 4], [29, 0, 15, 29, 28, 40, 72, 21, 29],
         [20, 15, 0, 15, 14, 25, 81, 9, 23], [21, 29, 15, 0, 4, 12, 92, 12, 25],
         [16, 28, 14, 4, 0, 16, 94, 9, 20], [31, 40, 25, 12, 16, 0, 95, 24, 36],
         [100, 72, 81, 92, 94, 95, 0, 90, 101], [12, 21, 9, 12, 9, 24, 90, 0, 15],
         [4, 29, 23, 25, 20, 36, 101, 15, 0]]


def show(name, cost):
    print(f"--- {name} (n = {len(cost)}) ---")
    hk, r1 = held_karp(cost)
    bf, r2 = brute_force(cost)
    nn, r3 = nearest_neighbour(cost)
    print("Held-Karp   :", hk, "|", fmt(r1), "| recomputed =", route_cost(cost, r1))
    print("Brute force :", bf, "|", fmt(r2))
    print("Nearest nbr :", nn, "|", fmt(r3))
    assert hk == bf == route_cost(cost, r1), "MISMATCH"
    print("PASS: Held-Karp cost equals brute-force cost\n")


def random_matrix(n, seed):
    rnd = random.Random(seed)
    pts = [(rnd.randint(0, 100), rnd.randint(0, 100)) for _ in range(n)]
    return [[round(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5) for b in pts] for a in pts]


def run_tests():
    show("Test 1", SAMPLE_1)
    show("Test 2", SAMPLE_2)
    show("Test 3 (own)", OWN_9)
    print("Benchmark (seconds, single run)")
    print(f"{'n':>3} {'Brute force':>13} {'Held-Karp':>11} {'Speed-up':>9}")
    for n in (6, 8, 10, 12):
        c = random_matrix(n, n)
        t = time.perf_counter(); b, _ = brute_force(c); tb = time.perf_counter() - t
        t = time.perf_counter(); h, _ = held_karp(c); th = time.perf_counter() - t
        assert b == h
        print(f"{n:>3} {tb:13.5f} {th:11.5f} {tb / th:8.1f}x")


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_tests()
    else:
        c = read_input()
        best, route = held_karp(c)
        print(best)
        print(fmt(route))
