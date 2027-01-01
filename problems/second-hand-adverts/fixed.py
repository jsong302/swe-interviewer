import logging
from dataclasses import dataclass

log = logging.getLogger(__name__)


class PictureError(Exception):
    pass


@dataclass(frozen=True)
class Message:
    id: str
    day: int
    picture: str  # the name of its file, empty when there is none


class MessageStore:
    def __init__(self):
        self.rows = []

    def older_than(self, day, skip, limit):
        old = sorted((m for m in self.rows if m.day < day), key=lambda m: m.day)
        return old[skip : skip + limit]

    def delete(self, ids):
        self.rows = [m for m in self.rows if m.id not in ids]


class PictureStore:
    def __init__(self):
        self.names = []
        self.faults = {}  # name -> how many more times it fails

    def delete(self, name):
        if self.faults.get(name, 0) > 0:
            self.faults[name] -= 1
            raise PictureError(name)
        if name in self.names:
            self.names.remove(name)


class Cleanup:
    KEEP_DAYS = 90

    def __init__(self, messages, pictures, wait, batch=500):
        self.messages = messages
        self.pictures = pictures
        self.wait = wait
        self.batch = batch

    def run(self, today):
        """Deletes the messages that are more than KEEP_DAYS days old. Keeps those whose picture cannot be deleted."""
        first_kept = today - self.KEEP_DAYS
        deleted = kept = 0
        while old := self.messages.older_than(first_kept, kept, self.batch):
            gone = [m.id for m in old if self._delete_picture(m)]
            self.messages.delete(gone)
            deleted += len(gone)
            kept += len(old) - len(gone)
            self.wait()  # lets the site write its new messages
        log.info("deleted %d messages, %d are left for the next run", deleted, kept)

    def _delete_picture(self, message):
        """Whether the message has no picture any more."""
        if message.picture:
            try:
                self.pictures.delete(message.picture)
            except PictureError as e:
                log.warning("message %s: picture not deleted: %s", message.id, e)
                return False
        return True


class Harness:
    def __init__(self, batch):
        self.store = MessageStore()
        self.files = PictureStore()
        self.cleanup = Cleanup(self.store, self.files, lambda: None, batch)

    def message(self, id, day, picture):
        self.store.rows.append(Message(id, day, picture))
        if picture:
            self.files.names.append(picture)

    def failPicture(self, name, times):
        self.files.faults[name] = times

    def run(self, today):
        self.cleanup.run(today)

    def messages(self):
        return [m.id for m in self.store.rows]

    def pictures(self):
        return list(self.files.names)
