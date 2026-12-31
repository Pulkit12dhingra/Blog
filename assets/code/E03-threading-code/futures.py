from concurrent.futures import ThreadPoolExecutor, as_completed
from vendor import VENDORS, fetch

with ThreadPoolExecutor(max_workers=2) as pool:
    futures = [pool.submit(fetch, v) for v in VENDORS]
    for future in as_completed(futures):
        print(future.result())
