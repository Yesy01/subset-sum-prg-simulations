import random

def sample_discrete(vals, probs):
    x = random.random()
    s = 0.0
    for v, p in zip(vals, probs):
        s += p
        if x < s:
            return v
    return vals[-1]  # Fallback in case of rounding errors
    
    
    
    
vals = ['A', 'B', 'C']
probs = [0.2, 0.5, 0.3]

print(sample_discrete(vals, probs))

samples = [sample_discrete(vals, probs) for _ in range(10000)]
print({v: samples.count(v)/len(samples) for v in vals})


# Uniform over alphabet S={a,…,z}
import string
def uniform_letter_v2():
   letters = list(string.ascii_lowercase) 
   probs = [1/26] * 26
   return sample_discrete(letters, probs)

def uniform_letter_v1():
    return random.choice(string.ascii_lowercase)


print("v1:", [uniform_letter_v1() for _ in range(10)])
print("v2:", [uniform_letter_v1() for _ in range(10)])