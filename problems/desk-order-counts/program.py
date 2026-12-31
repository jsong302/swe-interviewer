class Desk:
    limit = 100
    refused = 0
    orders = []

    def send(self, size):
        if size > self.limit:
            self.refused += 1
        else:
            self.orders += [size]


class Options(Desk):
    limit = 50


a, b, c = Desk(), Desk(), Options()
a.send(80)
b.send(120)
c.send(80)

Desk.limit = 200
Desk.refused = 5
b.send(120)
c.send(120)
print(a.refused, b.refused, c.refused)

Desk.orders = []
a.send(10)
d = Desk()
d.send(7)
print(a.orders)
print(b.orders)
print(c.orders)
print(Desk.orders)
