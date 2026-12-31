from time import perf_counter
from vendor import VENDORS, fetch

def main():
    start = perf_counter()
    results = [fetch(v) for v in VENDORS]
    print(results)
    print("total:", sum(n for _, n in results))
    print(f"elapsed: {perf_counter()-start:.2f}s")

if __name__ == "__main__":
    main()
