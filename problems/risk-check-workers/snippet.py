import json
import threading
import time
from multiprocessing import Process

limits = {}
journal = None
journal_lock = threading.Lock()


def write(text):
    with journal_lock:
        journal.write(text + "\n")
        journal.flush()


def say_alive():
    while True:
        write("alive")
        time.sleep(1)


def check_desk(desk):
    limit = limits[desk]
    write(f"checking {desk} against {limit}")
    # ... a long calculation ...
    write(f"{desk} is done")


def main():
    global journal
    journal = open("risk.log", "a")
    with open("limits.json") as file:
        limits.update(json.load(file))
    threading.Thread(target=say_alive, daemon=True).start()
    workers = [Process(target=check_desk, args=(desk,)) for desk in limits]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()


if __name__ == "__main__":
    main()
