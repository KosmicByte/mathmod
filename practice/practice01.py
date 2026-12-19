import numpy as np

# Convert Python List into a NumPy Array and display the properties of the array

# Python List
my_list = [x*10 for x in range(1,11)]

# List to Array
my_array = np.array(my_list)
print(my_array)

# Display the properties of the array
print("\nDimension:", my_array.ndim)
print("\nShape:", my_array.shape)
print("\nType:", my_array.dtype)
print("\nSize:", my_array.size)

# Reshaping the array

my_array = np.array(my_list).reshape(10,1)
print("\nReshaped into a 2D array (10x1) from a (1x10): ",my_array)

# Display the properties of the array post reshaping
print("\nDimension:", my_array.ndim)
print("\nShape:", my_array.shape)
print("\nType:", my_array.dtype)
print("\nSize:", my_array.size)