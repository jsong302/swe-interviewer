"""Writes down every event of the night and works out each answer from that list."""


class JobBoard:
    def __init__(self):
        self.needs = {}  # name -> names
        self.events = []  # ("start", run, name), ("end", run, name, ok, output), ("ask", 0, name)

    def add(self, name, needs):
        if name in self.needs or not set(needs) <= set(self.needs):
            return False
        self.needs[name] = needs
        return True

    def output(self, name, before=None):
        """What the job had written at that moment"""
        written = [e[4] for e in self.events[:before] if e[0] == "end" and e[2] == name and e[3]]
        return written[-1] if written else None

    def position(self, kind, run):
        return next(i for i, e in enumerate(self.events) if e[0] == kind and e[1] == run)

    def going(self, name=None):
        ended = [e[1] for e in self.events if e[0] == "end"]
        return [e[1] for e in self.events if e[0] == "start" and e[1] not in ended and name in (None, e[2])]

    def state(self, name):
        if name not in self.needs:
            return None
        if self.going(name):
            return "running"
        if [n for n in self.needs[name] if self.state(n) != "done"]:
            return "waiting"
        ends = [e for e in self.events if e[0] == "end" and e[2] == name]
        if not ends:
            return "ready"
        began = self.position("start", ends[-1][1])
        asked = ("ask", 0, name) in self.events[began:]
        if asked or [n for n in self.needs[name] if self.output(n, began) != self.output(n)]:
            return "ready"
        return "done" if ends[-1][3] else "failed"

    def next(self):
        for name in self.needs:
            if self.state(name) == "ready":
                run = 1 + sum(1 for e in self.events if e[0] == "start")
                self.events.append(("start", run, name))
                return f"{run} {name}"
        return None

    def end(self, run, ok, output):
        if run not in self.going():
            return False
        name = self.events[self.position("start", run)][2]
        self.events.append(("end", run, name, ok, output))
        return True

    def done(self, run):
        return self.end(run, True, run)

    def doneWith(self, run, digest):
        return self.end(run, True, digest)

    def failed(self, run):
        return self.end(run, False, None)

    def rerun(self, name):
        if name not in self.needs:
            return False
        self.events.append(("ask", 0, name))
        return True

    def counts(self):
        states = [self.state(n) for n in self.needs]
        return [states.count(s) for s in ("waiting", "ready", "running", "done", "failed")]

    def failures(self):
        return [n for n in self.needs if self.state(n) == "failed"]
