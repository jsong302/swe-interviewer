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
        self.lock = Lock()
        self.pending = []
        self.last_fill = 0

    def on_fill(self, fill, now):
        with self.lock:
            self.pending.append(fill)
            self.last_fill = now
            if len(self.pending) == self.max_rows:
                self.flush()

    def on_timer(self, now):
        with self.lock:
            if self.pending and now - self.last_fill >= self.max_wait:
                self.flush()

    def flush(self):
        rows, self.pending = self.pending, []
        try:
            self.db.insert(rows)
        except DbError as e:
            log.warning("insert of %d fills failed: %s", len(rows), e)

    def close(self):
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
