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
            except Exception:
                return None
            succeeded += 1
            return result

        return limited

    return decorate


# The code below connects your work to the tests. Leave it as it is.
def run(limit, calls):
    ran = []

    @at_most(limit)
    def buy(price, size=1):
        """Buy some shares."""
        ran.append("buy")
        if size <= 0:
            raise ValueError("bad size")
        return price * size

    @at_most(limit + 1)
    def sell(price, size=1):
        """Sell some shares."""
        ran.append("sell")
        if size <= 0:
            raise ValueError("bad size")
        return -price * size

    results = []
    for name, price, options in calls:
        function = buy if name == "buy" else sell
        try:
            results.append(function(price, **options))
        except (LimitReached, ValueError) as error:
            results.append(type(error).__name__)
    about = [buy.__name__, buy.__doc__, sell.__name__, sell.__doc__]
    return {"results": results, "ran": len(ran), "about": about}
