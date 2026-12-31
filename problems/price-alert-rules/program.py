def make_rules(levels, checked=[]):
    rules = []
    for level in levels:
        def rule(price, hits=[]):
            checked.append(price)
            if price >= level:
                hits.append(price)
            return len(hits)
        rules.append(rule)
    return rules, checked


one, log_one = make_rules([10, 20, 30])
print([rule(25) for rule in one])

two, log_two = make_rules([30, 20, 10])
print([rule(25) for rule in two])
two[0](15)
print([rule(25) for rule in two])

three, log_three = make_rules([5], [])
three[0](7)
print(len(log_one), len(log_two), len(log_three))
