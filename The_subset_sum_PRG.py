# import random

# def subset_sum_prg(seed_bits, a_list, q):
#     """Pseudorandom generator based on the subset-sum problem.
    
#     Args:
#         seed_bits: List of bits (0 or 1) used as the seed.
#         a_list: List of integers [a1, a2, ..., an].
#         q: A modulus integer.
        
#     Returns:
#         An integer in the range [0, q-1] computed as the sum of ai * si mod q,
#         where si are the bits from seed_bits.
#     """
#     s = sum(b * a for b, a in zip(seed_bits, a_list)) % q
#     m = (q-1).bit_length()  # Number of bits needed to represent q-1
#     return [(s >> i) & 1 for i in range(m)]

# def test_dist(n=24):
#     q = 2**(2**8) - 159  # some large-ish q; any big q works
#     a = [random.randrange(q) for _ in range(n)]
#     counts = {}
#     trials = 5000
#     for _ in range(trials):
#         seed = [random.getrandbits(1) for __ in range(n)]
#         bits = subset_sum_prg(seed, a, q)
#         key = tuple(bits[:12])  # look at 12-bit prefix
#         counts[key] = counts.get(key, 0) + 1
#     return counts


#!/usr/bin/env python3
# prg_minimal.py -- minimal subset-sum PRG experiment and local outputs

import random, collections, math
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import argparse

def subset_sum_prg(seed_bits, a_list, q):
    s = sum(b * a for b, a in zip(seed_bits, a_list)) % q
    m = (q-1).bit_length()
    return [(s >> i) & 1 for i in reversed(range(m))]

def run(n, trials, prefix_bits, seed):
    if seed is not None:
        random.seed(seed)
    q = 2**(2**8) - 159
    a_list = [random.randrange(q) for _ in range(n)]
    counts = collections.Counter()
    for _ in range(trials):
        seed_bits = [random.getrandbits(1) for _ in range(n)]
        bits = subset_sum_prg(seed_bits, a_list, q)
        counts[tuple(bits[:prefix_bits])] += 1
    return counts, a_list, q

def save_csv(counts, outcsv, total):
    rows = []
    for k, v in counts.items():
        b = "".join(str(x) for x in k)
        rows.append({"prefix_bin": b, "value": int(b,2), "count": v, "freq": v/total})
    df = pd.DataFrame(rows).sort_values(["count","value"], ascending=[False,True]).reset_index(drop=True)
    df.to_csv(outcsv, index=False)
    return df

def quick_plots(df, total, outdir, topk=20):
    outdir.mkdir(parents=True, exist_ok=True)
    top = df.head(topk)
    plt.figure(figsize=(10,4))
    plt.bar(range(len(top)), top['count'])
    plt.xticks(range(len(top)), top['prefix_bin'], rotation=90)
    plt.title(f"Top {topk} prefixes")
    plt.tight_layout()
    plt.savefig(outdir / "topk.png")
    plt.close()

    plt.figure(figsize=(6,3))
    plt.hist(df['freq'], bins=25)
    plt.title("Histogram of observed frequencies")
    plt.tight_layout()
    plt.savefig(outdir / "hist.png")
    plt.close()

def summary_stats(df, total, prefix_bits, q):
    freqs = df['freq']
    entropy = -sum(p * math.log2(p) for p in freqs if p>0)
    expected = total / (2**prefix_bits)
    distinct = len(df)
    return {"trials": total, "distinct": distinct, "entropy_bits": entropy, "expected_per_bucket": expected, "q_bits": q.bit_length()}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=24)
    p.add_argument("--trials", type=int, default=5000)
    p.add_argument("--prefix-bits", type=int, default=12)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--outdir", type=str, default="prg_results")
    args = p.parse_args()

    outdir = Path(args.outdir)
    counts, a_list, q = run(args.n, args.trials, args.prefix_bits, args.seed)
    df = save_csv(counts, outdir / "prefix_frequencies.csv", args.trials)
    quick_plots(df, args.trials, outdir)
    stats = summary_stats(df, args.trials, args.prefix_bits, q)

    print("Saved outputs to", outdir.resolve())
    for k,v in stats.items():
        print(f"{k}: {v}")
    print("\nTip: increase --trials or lower --prefix-bits (e.g. 8) for clearer stats.")
