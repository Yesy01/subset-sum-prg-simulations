import random

def bernoulli(p):
    return 1 if random.random() < p else 0 



samples = [bernoulli(0.3) for _ in range(10)]
print(samples)


def binomial(p, n):
    return sum(bernoulli(p) for _ in range(n))

print(binomial(0.5, 10))
trials = 10000
samples = [binomial(0.5, 10) for _ in range(trials)]


from collections import Counter
counts = Counter(samples)

for k in sorted(counts):
    print(f"{k}: {counts[k]/trials:.3f}")