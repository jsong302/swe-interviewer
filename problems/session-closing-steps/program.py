log = []


class Step:
    def __init__(self, name, *handled):
        self.name, self.handled = name, handled

    def __enter__(self):
        log.append("+" + self.name)

    def __exit__(self, kind, error, trace):
        log.append("-" + self.name)
        return kind is not None and issubclass(kind, self.handled)


def close(orders):
    done = 0
    try:
        for order in orders:
            with Step("a", ValueError), Step("b", KeyError):
                if order == 0:
                    return done
                if order > 50:
                    raise RuntimeError
                if order < 0:
                    raise KeyError
                done += order
            log.append(str(done))
    except RuntimeError:
        log.append("stop")
    finally:
        done += 100
        log.append("end")
    return done


for orders in ([3, -1, 0], [4, 60, 5]):
    print(close(orders))
    print(*log)
    log.clear()
