from itertools import permutations


def journey(tickets):
    """Tries every order of the tickets and keeps the first journey in the alphabet."""
    possible = []
    for order in permutations(tickets):
        if order and all(ride[1] == following[0] for ride, following in zip(order, order[1:])):
            possible.append([order[0][0]] + [ride[1] for ride in order])
    return min(possible, default=[])
