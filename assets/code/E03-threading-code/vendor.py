from time import sleep

# Vendor name, simulated network wait (s), stock units
VENDORS = [("A", 0.40, 12), ("B", 0.15, 8),
           ("C", 0.30, 15), ("D", 0.10, 5)]

def fetch(vendor):
    name, delay, stock = vendor
    sleep(delay)  # simulate blocking network I/O
    return name, stock
