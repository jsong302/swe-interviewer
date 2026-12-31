import logging
from threading import Lock

log = logging.getLogger("fills")
log.addHandler(logging.NullHandler())


class DbError(Exception):
    pass


class FillWriter:
    def __init__(self, db, max_rows, max_wait):
        self.db = db
        self.max_rows = max_rows
        self.max_wait = max_wait
        self.lock = Lock()  # held only to touch `pending`, never during an insert
        self.pending = []  # (time, fill), oldest first

    def on_fill(self, fill, now):
        with self.lock:
            self.pending.append((now, fill))

    def on_timer(self, now):
        while self._due(now) and self._write_batch():
            pass

    def _due(self, now):
        with self.lock:
            return len(self.pending) >= self.max_rows or (
                bool(self.pending) and now - self.pending[0][0] >= self.max_wait
            )

    def _write_batch(self):
        with self.lock:
            rows = [fill for _, fill in self.pending[: self.max_rows]]
        try:
            self.db.insert(rows)
        except DbError as e:
            log.warning("insert of %d fills failed, will retry: %s", len(rows), e)
            return False
        with self.lock:
            del self.pending[: len(rows)]
        return True

    def close(self):
        while self.pending and self._write_batch():
            pass
        if self.pending:
            log.error("closing with fills not stored: %s", [fill for _, fill in self.pending])
        self.db.close()


class Db:
    def __init__(self, max_rows):
        self.max_rows, self.rows, self.failures = max_rows, [], 0

    def insert(self, rows):
        if self.failures > 0 or len(rows) > self.max_rows:
            self.failures -= 1
            raise DbError("not available")
        self.rows += rows

    def close(self):
        pass


class Harness:
    def __init__(self, max_rows, max_wait):
        self.db = Db(max_rows)
        self.writer = FillWriter(self.db, max_rows, max_wait)

    def fill(self, id, now):
        self.writer.on_fill(id, now)

    def timer(self, now):
        self.writer.on_timer(now)

    def failInserts(self, count):
        self.db.failures = count

    def close(self):
        self.writer.close()

    def stored(self):
        return list(self.db.rows)
