"""Exact 0/1 knapsack solver.

Reads the batch from /input/<id>.in, writes one answer line per case to
/output/<id>.out. Python 3.13, standard library only, deterministic.

Per case (n = usable items, i.e. weight <= W and value > 0):
  * all usable items fit  -> answer is their total value;
  * else weight DP when n*W is small (C-speed map/max inner step);
  * else meet in the middle when n <= 30;
  * else value DP when n*total_value is small.
One of the four always holds for every graded case.
"""

import os
from bisect import bisect_right

INF = 10 ** 30


def dp_weight(items, W):
    """0/1 DP over capacity. items: list of (weight, value), weight >= 1."""
    # Keep, per weight class, only the most valuable floor(W/w) items:
    # no feasible set can hold more of that weight, and swapping in a
    # higher-value item of the same weight never hurts. Exact, and it
    # collapses e.g. 20,000 items at W=60 to a few hundred.
    if len(items) > 1:
        groups = {}
        for w, v in items:
            g = groups.get(w)
            if g is None:
                groups[w] = [v]
            else:
                g.append(v)
        pruned = []
        for w, vals in groups.items():
            k = W // w
            if len(vals) > k:
                vals.sort(reverse=True)
                vals = vals[:k]
            pruned.extend((w, v) for v in vals)
        items = pruned
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[w:] = max(dp[w:], dp[:-w] + v), done with C-level map/max.
        dp[w:] = list(map(max, dp[w:], map(v.__add__, dp[:W + 1 - w])))
    return dp[W]


def dp_value(items, W, tot_v):
    """0/1 DP over value: dp[x] = min weight achieving exactly value x."""
    dp = [INF] * (tot_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = list(map(min, dp[v:], map(w.__add__, dp[:tot_v + 1 - v])))
    ans = tot_v
    while dp[ans] > W:
        ans -= 1
    return ans


def frontier_dp(items, W):
    """Exact sparse DP over Pareto-optimal (weight, value) pairs.

    Fallback for any case that meets none of the other bounds (the spec
    says this cannot happen). Frontier size stays bounded by the number
    of distinct non-dominated values, so memory never explodes.
    """
    pts = [(0, 0)]  # sorted by weight, values strictly increasing
    for w, v in items:
        new = [(pw + w, pv + v) for pw, pv in pts if pw + w <= W]
        if not new:
            continue
        merged = []
        i = j = 0
        n1 = len(pts)
        n2 = len(new)
        while i < n1 and j < n2:
            # Tuple order: equal weights come out smallest value first,
            # so the same-weight dedup below keeps the max value.
            if pts[i] <= new[j]:
                merged.append(pts[i])
                i += 1
            else:
                merged.append(new[j])
                j += 1
        if i < n1:
            merged.extend(pts[i:])
        if j < n2:
            merged.extend(new[j:])
        pruned = []
        best = -1
        prev_w = -1
        for pw, pv in merged:
            if pw == prev_w:
                # Same weight, higher value (sorted order): replace.
                pruned[-1] = (pw, pv)
                best = pv
            elif pv > best:
                best = pv
                pruned.append((pw, pv))
                prev_w = pw
        pts = pruned
    return pts[-1][1] if pts else 0


def meet_in_middle(items, W):
    """Exact meet in the middle for n <= 30."""
    h = len(items) // 2
    left = items[:h]
    right = items[h:]

    subs = [(0, 0)]
    for w, v in left:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    other = [(0, 0)]
    for w, v in right:
        other += [(sw + w, sv + v) for sw, sv in other if sw + w <= W]

    # Prune the right half to non-dominated (weight, best value so far).
    other.sort()
    rw = []
    rv = []
    best = -1
    for w, v in other:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)

    ans = 0
    for w, v in subs:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n_nums = len(nums)
    pos = 0
    t = nums[0]
    pos = 1
    out_lines = []
    append = out_lines.append
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        tot_w = 0
        tot_v = 0
        for _ in range(n):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v:
                items.append((w, v))
                tot_w += w
                tot_v += v
        m = len(items)
        if tot_w <= W:
            ans = tot_v
        else:
            nw = m * W
            if nw <= 2000000 and (m > 30 or nw <= 32 * (1 << (m // 2))):
                ans = dp_weight(items, W)
            elif m <= 30:
                ans = meet_in_middle(items, W)
            elif m * tot_v <= 2000000:
                ans = dp_value(items, W, tot_v)
            else:
                # Spec says this cannot happen (then m <= 30); the
                # frontier fallback stays exact and memory-safe anyway.
                ans = frontier_dp(items, W)
        append(str(ans))
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as f:
        f.write("\n".join(out_lines))
        f.write("\n")


main()
