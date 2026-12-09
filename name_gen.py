import random
import string

used = set()

def generate_unique_name():
    while True:
        letters = ''.join(random.choices(string.ascii_uppercase, k=3))
        number = random.randint(0, 999)
        name = f"{letters}-{number:03d}"

        if name not in used:
            used.add(name)
            return name

