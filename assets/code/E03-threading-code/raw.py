from threading import Thread
from vendor import VENDORS, fetch

def check(vendor):
    print(fetch(vendor))

threads = [Thread(target=check, args=(v,))
           for v in VENDORS[:2]]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("both finished")
