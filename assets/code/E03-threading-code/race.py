from threading import Thread, Barrier

stock = 0
both_read = Barrier(2, timeout=2)

def add_one():
    global stock
    old = stock
    both_read.wait()  # force both reads before writes
    stock = old + 1

threads = [Thread(target=add_one) for _ in range(2)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("stock:", stock)
