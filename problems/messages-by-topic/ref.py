from collections import OrderedDict


class _Node:
    """One step of a dotted name. The children are the levels that may follow."""

    __slots__ = ("children", "programs", "last")

    def __init__(self):
        self.children = {}
        self.programs = OrderedDict()  # the keys are those that subscribed to the pattern that ends here
        self.last = None  # last message of the topic that ends here

    def make(self, name):
        """The node where a dotted name ends."""
        node = self
        for level in name.split("."):
            if level not in node.children:
                node.children[level] = _Node()
            node = node.children[level]
        return node


class MessageRouter:
    def __init__(self):
        self._patterns = _Node()  # "*" and ">" are stored like any other level
        self._topics = _Node()

    def subscribe(self, program, pattern):
        self._patterns.make(pattern).programs[program] = True

    def unsubscribe(self, program, pattern):
        node, path = self._patterns, []
        for level in pattern.split("."):
            path.append((node, level))
            node = node.children.get(level)
            if node is None:
                return False
        if program not in node.programs:
            return False
        del node.programs[program]
        for parent, level in reversed(path):  # drop what nobody needs any more
            child = parent.children[level]
            if child.children or child.programs:
                break
            del parent.children[level]
        return True

    def publish(self, topic, message):
        self._topics.make(topic).last = message
        found, nodes = set(), [self._patterns]
        for level in topic.split("."):
            found.update(*(node.children[">"].programs for node in nodes if ">" in node.children))
            nodes = [node.children[key] for node in nodes for key in (level, "*") if key in node.children]
        found.update(*(node.programs for node in nodes))
        return sorted(found)

    def subscribeWithLast(self, program, pattern):
        self.subscribe(program, pattern)
        found = [(self._topics, "")]  # nodes that fit the pattern so far, with their names
        for level in pattern.split("."):
            if level == ">":
                found = [below for node, name in found for below in self._all_below(node, name)]
            elif level == "*":
                found = [(child, name + "." + key) for node, name in found for key, child in node.children.items()]
            else:
                found = [(node.children[level], name + "." + level) for node, name in found if level in node.children]
        return sorted([name[1:], node.last] for node, name in found if node.last is not None)

    def _all_below(self, node, name):
        for key, child in node.children.items():
            yield child, name + "." + key
            yield from self._all_below(child, name + "." + key)
