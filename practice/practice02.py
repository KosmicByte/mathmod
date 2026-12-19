import numpy as np

## Ones Array
## n = np.ones((rows,cols), dtype)

n = np.ones((2,5), dtype=int)
print(n)


## Zeros Array

n1 = np.zeros((2, 5), dtype=int)
print(n1)

## Arange - end not inclusive

n2 = np.arange(2, 5, dtype=int)
print(n2)

## linespace

n3 = np.linspace(0, 100, 11, dtype=int)
print(n3)