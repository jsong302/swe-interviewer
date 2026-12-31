import logging
import random

log = logging.getLogger("orders")
log.disabled = True


class GatewayError(Exception):
    pass


class Refused(GatewayError):
    pass


class Busy(GatewayError):
    pass


class NoReply(GatewayError):
    pass


class OrderSender:
    def __init__(self, gateway, clock, max_attempts=4):
        self.gateway = gateway
        self.clock = clock
        self.max_attempts = max_attempts
        self.last_id = 0

    def submit(self, order):
        order_id = self.new_id()  # one id for all attempts, so the venue can drop repeats
        may_be_live = False
        delay_ms = 10
        for attempt in range(1, self.max_attempts + 1):
            if attempt > 1:
                self.clock.sleep(delay_ms * random.uniform(0.5, 1.5))
                delay_ms *= 2
            if self.clock.now() >= order.good_until:
                break
            try:
                self.gateway.send(order_id, order)
                return "ACCEPTED"
            except Refused:
                return "REJECTED"
            except Busy as e:
                log.warning("send failed, attempt %d: %r", attempt, e)
            except NoReply as e:
                log.warning("send failed, attempt %d: %r", attempt, e)
                may_be_live = True
        return "UNKNOWN" if may_be_live else "REJECTED"

    def new_id(self):
        self.last_id += 1
        return self.last_id


# Everything below only drives the sender with a pretend gateway and clock.
class Order:
    def __init__(self, good_until):
        self.good_until = good_until


class PretendClock:
    def __init__(self):
        self.time = 0

    def now(self):
        return self.time

    def sleep(self, ms):
        self.time += ms


class PretendGateway:
    """Answers from a list. The last answer repeats."""

    def __init__(self, answers, clock):
        self.answers, self.clock = answers, clock
        self.live, self.messages, self.late = set(), 0, 0

    def send(self, order_id, order):
        answer = self.answers[min(self.messages, len(self.answers) - 1)]
        self.messages += 1
        self.late += self.clock.now() >= order.good_until
        if answer == "busy":
            raise Busy()
        if answer == "lost on the way":
            self.clock.sleep(50)
            raise NoReply()
        if order_id not in self.live and answer == "refused":
            raise Refused()
        self.live.add(order_id)
        if answer == "live but reply lost":
            self.clock.sleep(50)
            raise NoReply()


class SubmitScript:
    def __init__(self, answers, good_until):
        self.good_until = good_until
        self.clock = PretendClock()
        self.gateway = PretendGateway(answers, self.clock)
        self.sender = OrderSender(self.gateway, self.clock)

    def submit(self):
        return self.sender.submit(Order(self.good_until))

    def liveOrders(self):
        return len(self.gateway.live)

    def messagesSent(self):
        return self.gateway.messages

    def sentTooLate(self):
        return self.gateway.late
