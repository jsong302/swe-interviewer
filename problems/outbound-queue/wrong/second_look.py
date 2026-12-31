# stage: 1
import heapq


class Message:
    """One message waiting to go to the exchange."""

    def __init__(self, queue, id, kind, added, number):
        self.queue = queue
        self.id = id
        self.kind = kind
        self.added = added
        self.number = number  # 1 for the first message of the day, then 2, 3, ...

    def rank(self):
        """Smaller goes first."""
        if self.queue.now - self.added > self.queue.max_wait:
            return (0, self.number, 0)
        return (1, self.kind, self.number)

    def __lt__(self, other):
        return self.rank() < other.rank()


class OutboundQueue:
    def __init__(self, max_wait):
        self.max_wait = max_wait
        self.now = 0
        self.count = 0
        self.waiting = {}  # id -> message
        self.queue = []

    def add(self, id, kind, now):
        self.now = now
        if id in self.waiting:
            return False
        self.count += 1
        message = Message(self, id, kind, now, self.count)
        self.waiting[id] = message
        heapq.heappush(self.queue, message)
        return True

    def withdraw(self, id):
        return self.waiting.pop(id, None) is not None

    def next(self, now):
        self.now = now
        if self.queue:
            heapq.heappush(self.queue, heapq.heappop(self.queue))
        while self.queue:
            message = heapq.heappop(self.queue)
            # Withdrawn messages stay in the queue until they reach the front.
            if self.waiting.get(message.id) is message:
                del self.waiting[message.id]
                return message.id
        return None

    def oldestWait(self, now):
        for message in self.waiting.values():
            return now - message.added
        return 0
