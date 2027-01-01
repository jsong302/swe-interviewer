lot = 2


def note(size, sizes=[]):
    sizes.append(size)
    return sizes


def shares(sizes, lot=lot):
    return sum(sizes) * lot


lot = 10
a = note(100)
b = note(250, [])
c = note(300)
note(50, b)
print(a, b, c)
print(shares(a))

hours = [[0, 0]] * 3
hours[0][1] = 5
hours[1] = hours[1] + [7]
hours[2][0] = 4
print(hours)

book = dict.fromkeys(["buy", "sell"], [])
book["buy"].append(10)
book["sell"] += [20]
book["buy"] = [30]
book["sell"].append(40)
print(book)
