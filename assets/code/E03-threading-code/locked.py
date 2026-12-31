from threading import Thread, Lock

stock = 0
lock = Lock()

def add_one():
    global stock
    with lock:
        old = stock
        stock = old + 1

threads = [Thread(target=add_one) for _ in range(2)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("stock:", stock)
