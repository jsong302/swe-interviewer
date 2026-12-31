import asyncio
import json
import os


class ExchangeSession:
    def __init__(self, reader, writer, journal):
        self.reader = reader
        self.writer = writer
        self.journal = journal
        self.working = {}  # order id -> order
        self.closed = asyncio.Event()

    async def run(self):
        self.tasks = [
            asyncio.create_task(self.send_heartbeats()),
            asyncio.create_task(self.read_replies()),
        ]
        await self.closed.wait()

    async def send_heartbeats(self):
        while True:
            self.writer.write(b'{"type": "heartbeat"}\n')
            await self.writer.drain()
            await asyncio.sleep(1)

    async def read_replies(self):
        async for line in self.reader:
            self.journal.write(line)
            self.journal.flush()
            os.fsync(self.journal.fileno())
            reply = json.loads(line)
            if reply["type"] == "filled":
                del self.working[reply["id"]]
