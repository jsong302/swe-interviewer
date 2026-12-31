"""Makes test cases in its own process: genrun.py gen.py stage seed count large out.jsonl"""

import json
import random
import sys
import types


def main():
    path, stage, seed, count, large, out = sys.argv[1:]
    module = sys.modules["gen"] = types.ModuleType("gen")
    ns = vars(module)
    with open(path, encoding="utf-8") as f:
        exec(compile(f.read(), "gen.py", "exec"), ns)
    fn = ns.get("large" if large == "1" else "gen")
    with open(out, "w", encoding="utf-8") as f:
        for i in range(int(count)):
            case = fn(int(stage), random.Random(int(seed) * 1_000_003 + i)) if fn else None
            if case is not None:
                f.write(json.dumps(case) + "\n")


main()
