import math

def cosine_similarity(a, b):
    if len(a) != len(b):
        raise ValueError("Vectors must have equal dimensions")
    # Step 1: Calculate dot product
    dotproduct = sum(x*y for x, y in zip(a,b))


    # Step 2: Calculate magnitude of a
    maga = math.sqrt(sum(x*x for x in a))

    # Step 3: Calculate magnitude of b
    magb = math.sqrt(sum(x*x for x in b))

    # Step 4: Return similarity
    if maga == 0 or magb == 0:
        return 0.0
    return dotproduct / (maga * magb)
    
