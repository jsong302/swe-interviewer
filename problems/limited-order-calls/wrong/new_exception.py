# stage: 1
from functools import wraps


class LimitReached(Exception):
    pass


def at_most(limit):
    """Lets a function succeed `limit` times, then refuses further calls."""

    def decorate(function):
        succeeded = 0

        @wraps(function)
        def limited(*args, **kwargs):
            nonlocal succeeded
            if succeeded >= limit:
                raise LimitReached(f"{function.__name__} has reached its limit of {limit}")
            try:
                result = function(*args, **kwargs)
            except ValueError as error:
                raise ValueError(str(error))
            succeeded += 1
            return result

        return limited

    return decorate


# The code below connects your work to the tests. Leave it as it is.
def run(limit, calls):
    ran, raised = 0, None

    def trade(value, size):
        nonlocal ran, raised
        ran += 1
        if size <= 0:
            raised = ValueError("bad size")
            raise raised
        return value * size

    decorator = at_most(limit)

    @decorator
    def buy(price, size=1):
        """Buy some shares."""
        return trade(price, size)

    @decorator
    def sell(price, size=1, fee=0):
        """Sell some shares."""
        return trade(-price, size) - fee

    results = []
    for name, args, options in calls:
        function = buy if name == "buy" else sell
        try:
            results.append(function(*args, **options))
        except LimitReached:
            results.append("LimitReached")
        except ValueError as error:
            results.append("ValueError" if error is raised else "another ValueError")
    about = [buy.__name__, buy.__doc__, sell.__name__, sell.__doc__]
    return {"results": results, "ran": ran, "about": about}
