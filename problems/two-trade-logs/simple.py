from datetime import datetime, timedelta
from fractions import Fraction


def reconcile(ours, broker, tolerance):
    midnight, apart = datetime(2000, 1, 1), timedelta(milliseconds=tolerance)
    voided = {line.split()[1] for line in ours if line.startswith("CANCEL")}
    left = []
    for line in ours:
        words = line.split()
        if words[0] == "TRADE" and words[1] not in voided:
            time = datetime.strptime("2000-01-01 " + words[2], "%Y-%m-%d %H:%M:%S.%f")
            left.append((time, len(left), words[1], (words[5], words[3], int(words[4]), Fraction(words[6]))))
    right = []
    for line in broker:
        trade_id, ms, symbol, side, quantity, price = line.split(",")
        time = midnight + timedelta(milliseconds=int(ms))
        right.append((time, len(right), trade_id, (symbol, {"B": "BUY", "S": "SELL"}[side], int(quantity), Fraction(price))))
    missing, extra = list(left), list(right)
    for mine in sorted(left, key=lambda t: t[:2]):
        fits = [theirs for theirs in extra if theirs[3] == mine[3] and abs(theirs[0] - mine[0]) <= apart]
        if fits:
            extra.remove(min(fits, key=lambda t: t[:2]))
            missing.remove(mine)
    return ["MISSING " + t[2] for t in missing] + ["EXTRA " + t[2] for t in extra]
