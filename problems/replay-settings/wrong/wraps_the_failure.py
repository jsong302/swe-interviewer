# stage: 1
from contextlib import contextmanager

MISSING = object()


@contextmanager
def changed(settings, changes):
    """Changes some settings for the length of a `with` block."""
    before = {name: settings.get(name, MISSING) for name in changes}
    settings.update(changes)
    try:
        yield
    except Exception as error:
        raise RuntimeError(f"block failed: {error}") from error
    finally:
        for name, value in before.items():
            if value is MISSING:
                settings.pop(name, None)
            else:
                settings[name] = value


# The code below connects your work to the tests. Leave it as it is.
def run(settings, blocks, ending):
    inside = {}
    failure = {"failed": RuntimeError("the replay failed"), "stopped": KeyboardInterrupt()}.get(ending)

    def enter(depth):
        if depth == len(blocks):
            inside.update(settings)
            if failure is not None:
                raise failure
            return
        changes, written = blocks[depth]
        with changed(settings, changes):
            settings.update(written)
            enter(depth + 1)

    try:
        enter(0)
        outcome = "finished"
    except (RuntimeError, KeyboardInterrupt) as error:
        outcome = ending if error is failure else "another exception"
    return {"inside": inside, "outcome": outcome, "after": settings}
