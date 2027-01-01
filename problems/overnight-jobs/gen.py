LAYERS = (1_000, 3_000, 4_000, 4_000, 6_000, 6_000)


class Night:
    """Follows a small night, so that the cases report runs that exist at moments that matter."""

    def __init__(self, rng, digests):
        self.rng, self.digests = rng, digests
        self.calls, self.needs, self.going, self.last, self.output, self.old = [], {}, {}, {}, {}, set()
        self.runs = 0
        self.bad = rng.choice((0.05, 0.1, 0.4))  # how often a run fails
        self.names = rng.sample("ABCDEFG", 7)  # the order added is not the order of the alphabet
        self.depth = {}  # jobs in the longest chain that ends with this one, at most six

    def call(self, method, *args):
        self.calls.append([method, list(args)])

    def read(self, name):
        return [self.output.get(n) for n in self.needs[name]]

    def state(self, name):
        if name in [job for job, _ in self.going.values()]:
            return "running"
        if any(self.state(n) != "done" for n in self.needs[name]):
            return "waiting"
        ok, read = self.last.get(name, (None, None))
        if ok is None or name in self.old or read != self.read(name):
            return "ready"
        return "done" if ok else "failed"

    def add(self):
        name = self.names[len(self.needs)]
        known = [n for n in self.needs if self.depth[n] < 6]
        needs = self.rng.sample(known, min(len(known), self.rng.choice((0, 1, 1, 1, 2, 2))))
        if len(known) > 1 and self.rng.random() < 0.4:  # the one before, and perhaps one from long ago
            needs = list(dict.fromkeys((known[-1], self.rng.choice(known))))
        self.needs[name] = needs
        self.depth[name] = 1 + max((self.depth[n] for n in needs), default=0)
        self.call("add", name, self.needs[name])

    def take(self):
        """Returns the number of the run, or none when nothing is ready."""
        self.call("next")
        name = next((n for n in self.needs if self.state(n) == "ready"), None)
        if name is None:
            return None
        self.runs += 1
        self.going[self.runs] = (name, self.read(name))
        self.old.discard(name)
        return self.runs

    def end(self, run, digest=None):
        name, read = self.going.pop(run)
        if self.rng.random() < (0.05 if digest else self.bad):
            self.call("failed", run)
            self.last[name] = (False, read)
            return
        if self.digests and (digest or self.rng.random() < 0.8):
            plain = [str(out) for out in (self.output.get(name),) if isinstance(out, int)]
            self.output[name] = digest or self.rng.choice(["x", "x", "x", "y", *plain * 2])
            self.call("doneWith", run, self.output[name])
        else:
            self.output[name] = run
            self.call("done", run)
        self.last[name] = (True, read)

    def rerun(self, name):
        self.call("rerun", name)
        self.old.add(name)

    def finish(self, only=None):
        """Runs what is ready, or only some of it, until nothing is left."""
        for run in list(self.going):
            self.end(run)
        while (only is None or only > 0) and (run := self.take()):
            self.end(run)
            only = only and only - 1


def gen(stage, rng):
    night = Night(rng, stage > 1)
    for _ in range(rng.randint(2, 6)):
        night.add()
    if rng.random() < 0.1:
        night.call("add", rng.choice(list(night.needs)), [])
        night.call("add", "Y", [night.names[0], "Z"])
        night.call("state", "Y")
        night.call("rerun", "Y")
    night.finish(rng.choice((None, None, 1, 2, 3)))
    for _ in range(rng.randint(2, 7)):
        name = rng.choice(list(night.needs))
        action = rng.choices(
            ("take", "end", "nobody", "rerun", "overtaken", "there and back", "the ends", "finish", "look", "add"),
            (4, 4, 1, 3, 3, 2, 3, 2, 3, 0.5),
        )[0]
        if action == "take":
            night.take()
        elif action == "end" and night.going:
            night.end(rng.choice(list(night.going)))
        elif action == "nobody":
            gone = rng.choice([n for n in (0, night.runs, night.runs + 1, *range(1, night.runs)) if n not in night.going])
            method = rng.choice(("done", "failed", "doneWith") if stage > 1 else ("done", "failed"))
            night.call(method, gone, *(["z"] if method == "doneWith" else []))
            night.call("counts")
        elif action == "rerun":
            night.rerun(name)
            for _ in range(rng.randint(0, 2)):
                night.take()
        elif action == "overtaken" and night.needs[name]:  # a job is running while something before it runs again
            night.finish()
            night.rerun(name)
            slow = night.take()
            need = rng.choice(night.needs[name])
            night.rerun(rng.choice((need, need, name)))
            other = night.take()
            for run in rng.sample((slow, other), 2):
                if run in night.going and rng.random() < 0.9:
                    night.end(run)
            night.call("state", name)
        elif action == "there and back":  # an output changes twice, and the jobs behind it may or may not notice
            for digest in "xyx":
                night.rerun(name)
                run = night.take()
                if run in night.going:
                    night.end(run, digest if stage > 1 else None)
                if rng.random() < 0.3:
                    night.take()
                if digest == "x":
                    night.call("counts")
                    if rng.random() < 0.6:
                        night.finish()
        elif action == "the ends":  # the first job runs again, perhaps the last one too, and those between may not have to
            night.finish()
            first, last = night.names[0], night.names[len(night.needs) - 1]
            for job in rng.choice(((first,), (first, last), (last, first))):
                night.rerun(job)
            runs = [night.take(), night.take()]
            for run in runs:
                if run in night.going:
                    night.end(run, "x" if stage > 1 else None)
            night.take()
        elif action == "finish":
            night.finish(rng.choice((None, 1, 2)))
        elif action == "look":
            what = rng.choice(("state", "counts", "failures"))
            night.call(what, *([name] if what == "state" else []))
        elif action == "add" and len(night.needs) < 7:
            night.add()
    night.call("counts")
    for name in night.needs:
        night.call("state", name)
    night.call("failures")
    night.take()
    return {"init": [], "calls": night.calls}


def large(stage, rng):
    if stage < 3:
        return None
    calls, layers, behind, number = [], [], {}, 0
    for depth, size in enumerate(LAYERS):
        layer = [f"{'pqrstu'[depth]}{n}" for n in range(size)]
        for name in layer:
            needs = rng.sample(layers[-1], rng.randint(1, 4)) if layers else []
            calls.append(["add", [name, needs]])
            behind[name] = []
            for need in needs:
                behind[need].append(name)
        layers.append(layer)

    def run(digest, looking=False):
        nonlocal number
        number += 1
        calls.append(["next", []])
        if looking:
            calls.append(["counts", []])
        calls.append(["doneWith", [number, digest]])

    # The first pass: hundreds of machines work on each layer and report in any order. The last job runs until the end.
    long = layers[-1].pop()
    for jobs in layers:
        for start in range(0, len(jobs), 500):
            runs = range(number + 1, number + 1 + len(jobs[start : start + 500]))
            number = runs[-1]
            for run_number in runs:
                calls.append(["next", []])
                if run_number % 6 == 0:
                    calls.append(["counts", []])
            for run_number in rng.sample(runs, len(runs)) if start else reversed(runs):
                calls.append(["doneWith", [run_number, "a"]])
                if run_number % 6 == 0:
                    calls.append(["counts", []])
    number += 1
    long_run = number
    calls.append(["next", []])
    for others in behind.values():
        if long in others:
            others.remove(long)

    everything = [name for layer in layers for name in layer]
    digests = dict.fromkeys(everything, "a")
    for n in range(10_000):
        # Most corrections are about jobs with few others behind them.
        name = rng.choice(rng.choices(layers, (1, 2, 5, 20, 200, 500))[0])
        calls += [["rerun", [name]], ["counts", []]]
        kind = rng.random()
        if kind < 0.15:  # fails first
            number += 1
            calls += [["next", []], ["failed", [number]], ["counts", []], ["failures", []], ["next", []], ["rerun", [name]]]
        if kind < 0.3:  # a new output, so everything directly behind it runs again
            digests[name] = f"v{n}"
        run(digests[name], looking=True)
        if kind < 0.3:
            for other in behind[name]:
                run(digests[other])
        if n % 2:
            calls.append(["next", []])
        if n % 2 == 0:
            calls.append(["state", [rng.choice(everything)]])
    calls += [["state", [long]], ["doneWith", [long_run, "a"]], ["state", [long]], ["next", []], ["counts", []]]
    return {"init": [], "calls": calls}
