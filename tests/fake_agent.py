"""Stands in for a coding agent: request on stdin, reply on stdout. FAKE_* settings change its mood."""

import json
import os
import re
import sys
import time

text = sys.stdin.read()
log = os.environ.get("FAKE_LOG")
if log:
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(text) + "\n")
time.sleep(float(os.environ.get("FAKE_DELAY", "0")))
if text.startswith("You review a finished"):
    said = re.findall(r"^\[\d+:\d\d\] Candidate: (.+)$", text, re.M)
    q = said[0] if said else ""
    n = len(re.findall(r"^\d+\. ", text[text.rfind("CHECKLIST.") :], re.M))
    print(
        json.dumps(
            {
                "summary": "You explained the cost early.",
                "ratings": [
                    {"area": "explaining", "rating": "strong", "finding": "You gave a cost.", "quote": q},
                    {"area": "fluency", "rating": "weak", "finding": "Invented.", "quote": "words nobody ever wrote here"},
                    {"area": "pushback", "rating": "good", "finding": "You held your ground.", "quote": q},
                    {"area": "priorities", "rating": "good", "finding": "Sensible order.", "quote": q},
                ],
                "checklist": [{"n": i, "seen": "yes" if i % 2 else "no", "quote": q} for i in range(n)],
                "issues": [{"n": 0, "found": "yes", "quote": q}],
                "misses": [{"topic": "Ordering after an update", "what": "You did not say where an updated key goes."}],
                "fixed": [],
            }
        )
    )
elif text.startswith("You are the tutor"):
    print("Let's go back to that point. What did you assume?")
else:
    print(os.environ.get("FAKE_SAYS", "What does that cost when nothing is stale?"))
