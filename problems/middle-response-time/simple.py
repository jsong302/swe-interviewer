class ResponseTimes:
    """Keeps pairs of time and count, and sorts them at every question."""

    def __init__(self):
        self.rows = []

    def add(self, time):
        self.addMany(time, 1)

    def addMany(self, time, count):
        self.rows.append([time, count])

    def remove(self, time):
        for row in self.rows:
            if row[0] == time and row[1] > 0:
                row[1] -= 1
                return True
        return False

    def middle(self):
        n = sum(count for _, count in self.rows)
        return self.valueAt(n // 2 if n % 2 == 0 else n // 2 + 1)

    def valueAt(self, position):
        if position < 1:
            return None
        for time, count in sorted(self.rows):
            if position <= count:
                return time
            position -= count
        return None
