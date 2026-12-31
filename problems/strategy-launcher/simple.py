"""Keeps the whole history of runs and works everything out again from it on each call."""


class Launcher:
    def __init__(self, slots, baseDelay, maxDelay, stableAfter, maxCrashes):
        self.slots, self.base, self.cap = slots, baseDelay, maxDelay
        self.stable, self.max_crashes = stableAfter, maxCrashes
        self.needs = {}
        self.past = {}  # name -> runs [readied, ended, crashed] and the word "reset"
        self.held = set()
        self.log = []

    def add(self, name, needs):
        if name in self.needs or any(n not in self.needs for n in needs):
            return False
        self.needs[name], self.past[name] = needs, []
        return True

    def crash_row(self, name):
        """(crashes in a row, time of the last one)"""
        row, last = 0, None
        for item in self.past[name]:
            if item == "reset":
                row = 0
            elif item[2]:
                readied, last, _ = item
                row = 1 if readied is not None and last - readied >= self.stable else row + 1
        return row, last

    def status(self, name):
        past = self.past[name]
        if past and past[-1] != "reset" and past[-1][1] is None:
            return "starting" if past[-1][0] is None else "running"
        return "failed" if self.crash_row(name)[0] >= self.max_crashes else "waiting"

    def may_start(self, name, now):
        if name in self.held or self.status(name) != "waiting":
            return False
        if any(self.status(n) != "running" for n in self.needs[name]):
            return False
        row, last = self.crash_row(name)
        return row == 0 or now >= last + min(self.cap, self.base * 2 ** (row - 1))

    def tick(self, now):
        out = []
        for name in self.needs:
            starting = sum(self.status(n) == "starting" for n in self.needs)
            if starting < self.slots and self.may_start(name, now):
                self.past[name].append([None, None, False])
                self.log.append(f"{now} START {name}")
                out.append(name)
        return out

    def ready(self, name, now):
        if name not in self.needs or self.status(name) != "starting":
            return False
        self.past[name][-1][0] = now
        return True

    def stop_broken(self, now, extra=()):
        doomed = list(extra)
        for name in self.needs:  # needs come before what relies on them
            if name not in doomed and self.status(name) in ("starting", "running"):
                if any(n in doomed or self.status(n) != "running" for n in self.needs[name]):
                    doomed.append(name)
        doomed.reverse()
        for name in doomed:
            self.past[name][-1][1] = now
            self.log.append(f"{now} STOP {name}")
        return doomed

    def exited(self, name, now):
        if name not in self.needs or self.status(name) not in ("starting", "running"):
            return []
        self.past[name][-1][1:] = [now, True]
        return self.stop_broken(now)

    def reset(self, name):
        if name not in self.needs or self.status(name) != "failed":
            return False
        self.past[name].append("reset")
        return True

    def hold(self, name, now):
        if name not in self.needs or name in self.held:
            return []
        self.held.add(name)
        return self.stop_broken(now, [name] if self.status(name) in ("starting", "running") else [])

    def release(self, name):
        if name not in self.held:
            return False
        self.held.remove(name)
        return True

    def state(self, name):
        if name not in self.needs:
            return None
        return "held" if name in self.held else self.status(name)

    def journal(self, since):
        return self.log[since:]
