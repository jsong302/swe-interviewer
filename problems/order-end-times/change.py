import logging
import time

log = logging.getLogger("journal")
log.disabled = True


class FillJournal:
    def __init__(self, file, capacity=10_000):
        self.file = file
        self.capacity = capacity
        self.pending = []
        self.waiting = 0
        self.closed = False

    def add(self, fill):
        if self.closed or self.waiting >= self.capacity:
            return False
        self.waiting += 1
        self.pending.append(fill)
        return True

    def run(self):
        while not self.closed:
            self.drain()
            time.sleep(0.01)

    def drain(self):
        batch = self.pending
        self.pending = []
        try:
            for fill in batch:
                self.file.write(fill)
                self.file.flush()
        except OSError as e:
            log.error("journal write failed: %s", e)
        self.waiting -= len(batch)

    def close(self):
        self.closed = True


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
