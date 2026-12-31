import logging
import threading
import time

log = logging.getLogger("journal")
log.disabled = True


class FillJournal:
    def __init__(self, file, capacity=10_000):
        self.file = file
        self.capacity = capacity
        self.pending = []  # accepted and not yet saved
        self.closed = False
        self.lock = threading.Lock()  # guards pending and closed, never held during a flush
        self.drain_lock = threading.Lock()  # one writer at a time: run() or close()

    def add(self, fill):
        with self.lock:
            if self.closed or len(self.pending) >= self.capacity:
                return False
            self.pending.append(fill)
            return True

    def run(self):
        while not self.closed:
            self.drain()
            time.sleep(0.01)

    def drain(self):
        """Saves what is waiting. Fills leave the list only once they are saved."""
        with self.drain_lock:
            with self.lock:
                batch = list(self.pending)
            if not batch:
                return True
            try:
                for fill in batch:
                    self.file.write(fill)
                self.file.flush()
            except OSError as e:
                log.error("journal write failed, %d fills still waiting: %s", len(batch), e)
                return False
            with self.lock:
                del self.pending[: len(batch)]
            return True

    def close(self):
        with self.lock:
            self.closed = True
        if not self.drain():
            raise OSError("closed with unsaved fills")


# Everything below only drives the journal with a pretend file, from one thread.
class PretendFile:
    def __init__(self):
        self.unsaved, self.saved, self.flushes, self.failures = [], [], 0, 0

    def write(self, fill):
        self.unsaved.append(fill)

    def flush(self):
        self.flushes += 1
        lines, self.unsaved = self.unsaved, []
        if self.failures:
            self.failures -= 1
            raise OSError("disk full")
        self.saved += lines


class JournalScript:
    def __init__(self, capacity):
        self.file = PretendFile()
        self.journal = FillJournal(self.file, capacity)

    def add(self, fill):
        return self.journal.add(fill)

    def drain(self):
        self.journal.drain()

    def close(self):
        self.journal.close()

    def failFlushes(self, count):
        self.file.failures = count

    def saved(self):
        return list(self.file.saved)

    def flushes(self):
        return self.file.flushes
