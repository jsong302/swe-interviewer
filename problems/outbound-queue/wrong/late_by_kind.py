# stage: 1
import heapq


class Message:
    """One message waiting to go to the exchange."""

    def __init__(self, id, kind, added, number):
        self.id = id
        self.kind = kind
        self.added = added
        self.number = number  # 1 for the first message of the day, then 2, 3, ...

    def __lt__(self, other):
        # Only fields that never change, so the heap stays valid as time passes.
        return (self.kind, self.number) < (other.kind, other.number)


class OutboundQueue:
    def __init__(self, max_wait):
        self.max_wait = max_wait
        self.count = 0
        self.waiting = {}  # id -> message, oldest first
        self.queue = []

    def add(self, id, kind, now):
        if id in self.waiting:
            return False
        self.count += 1
        message = Message(id, kind, now, self.count)
        self.waiting[id] = message
        heapq.heappush(self.queue, message)
        return True

    def withdraw(self, id):
        return self.waiting.pop(id, None) is not None

    def next(self, now):
        # If anything is late, the oldest message is, and it goes first.
        if self.oldestWait(now) > self.max_wait:
            late = [m for m in self.waiting.values() if now - m.added > self.max_wait]
            oldest = min(late).id
            del self.waiting[oldest]
            return oldest
        while self.queue:
            message = heapq.heappop(self.queue)
            # Messages already gone stay in the queue until they reach the front.
            if self.waiting.get(message.id) is message:
                del self.waiting[message.id]
                return message.id
        return None

    def oldestWait(self, now):
        for message in self.waiting.values():
            return now - message.added
        return 0
