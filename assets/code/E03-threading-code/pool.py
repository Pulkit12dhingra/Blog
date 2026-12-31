from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from vendor import VENDORS, fetch

def main():
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(fetch, VENDORS))
    print(results)
    print("total:", sum(n for _, n in results))
    print(f"elapsed: {perf_counter()-start:.2f}s")

if __name__ == "__main__":
    main()
