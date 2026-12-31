# Writing a problem

One folder per problem: `problems/<id>/`, holding `problem.json` and the files below. A problem is
only offered once every check passes:

```
python -m swei check problems/<id>          # about 20 seconds
```

`tests/fixtures/stale-quotes/` is a complete live-coding example. Read it first.

## Rules for every round

- **Fresh.** Do not copy or lightly reword a known question from any firm, site or book. Set it in
  trading systems, and make the setting matter to the solution. Name no real firm.
- **Senior level.** Someone with five or more years should be stretched, not tricked. Difficulty comes
  from a changing requirement, a cost, or an awkward edge, never from vague wording.
- **Plain wording.** Short sentences. Define every trading term in half a sentence. State every rule
  the tests rely on: ties, empty input, units, boundaries, ordering. The candidate cannot see the
  tests, so a rule that is only in the tests is a bug in the problem.
- **No giveaways.** Title, topics, wording, starter code, opening question and probes never name the
  data structure, algorithm, bug or weakness.
- In text fields, `` `code` `` and blank lines between paragraphs are the only formatting.

## `problem.json`, common fields

| Field | Meaning |
|---|---|
| `id` | Same as the folder name, lowercase with hyphens |
| `round` | `live`, `test`, `review` or `design` |
| `title` | Two to five words, sentence case |
| `topics` | Two or three broad areas a candidate may filter by, such as "market data" or "concurrency" |
| `checklist` | At least three things a strong candidate does. Shown only at the debrief. Each is one observable behaviour. For `design`, see below. |

`model.md` is the model answer, shown at the debrief: the idea, why it works, its cost, the traps, and what
a strong candidate would say out loud. 200 to 500 words, plain Markdown. Do not paste the reference
code, because the page shows it next to the text.

## Coding rounds (`live`, `test`, `review`)

More `problem.json` fields:

| Field | Meaning |
|---|---|
| `entry` | `{"python": name, "java_class": Name}` for a class, plus `"java_method": name` for a function (a static method). Method names are camelCase in both languages, so one test case drives both. |
| `limit_ms` | `{"python": n, "java": n}`: how long the one large test may take. References must finish in half of it. Leave it out when no stage is about speed. Keep limits at 1000 ms or more for Python and 500 ms or more for Java, so a slower laptop still passes. |
| `tol` | Tolerance for decimals. Leave it out for exact answers. Prefer whole numbers (ticks, cents). |
| `starter` | `{"python": code, "java": code}`: signatures only, and it must compile. A signature for stage 1 only. |
| `stages` | A list, described next |

Each stage:

| Field | Meaning |
|---|---|
| `title`, `prompt` | The wording. Include limits on input size when speed matters. |
| `signatures` | `{"python": "...", "java": "..."}`: what this stage adds |
| `examples` | At least two cases with `expected`. Their run is visible to the candidate. |
| `edge` | Optional hidden fixed cases with `expected`, for boundaries random tests rarely hit |
| `opening` | The interviewer's first question for this stage. It starts the candidate explaining. |
| `hints` | At least three, from a nudge to nearly the idea. Each stands alone. The last still leaves work to do. |
| `probes` | Two to four follow-ups an interviewer can ask at this stage, on cost, edges, or how it behaves in production. They must not reveal the answer. |

`opening`, `hints` and `probes` are not needed for `test`.

A case is `{"args": [...]}` for a function, or `{"init": [...], "calls": [["method", [args]], ...]}` for a
class. For a class, `expected` lists each call's return value, with `null` for void. Values are JSON:
whole numbers, decimals, booleans, strings, `null`, lists, and objects with string keys. Java parameters
may be `int`, `long`, `double`, `boolean`, `String`, arrays, `List<...>` and `Map<...>`. Return the same types.
Constructors are matched by their number of parameters, so do not overload. A case cannot expect an exception: let a small
driver class catch it and return a value.

Files:

| File | Meaning |
|---|---|
| `gen.py` | `gen(stage, rng)` returns one small random case (stage counts from 1). `large(stage, rng)` returns one big case, or `None` when that stage is not about speed. Use only `rng` for randomness and import only the standard library. Random cases must reach every rule. |
| `ref.py`, `Ref.java` | The reference solutions. **One solution covers all stages**: later stages add methods or input size, and never change what an earlier call returns. |
| `simple.py` | Slow, obviously correct, and written with a different idea from the reference, so that both are unlikely to share a mistake |
| `slow.py`, `Slow.java` | Correct but too slow. First line `# stage: N` or `// stage: N`, the stage whose large test it must fail. Several are allowed: `slow2.py`. Not used for `review`. |
| `wrong/*.py`, `wrong/*.java` | At least three plausible mistakes a good candidate makes. First line `# stage: N` or `// stage: N`, the stage whose tests must catch it, without the large case. |

The page shows the reference at the debrief, so write it as good, readable, idiomatic code.

### Live coding: exactly three stages

About 12 minutes each. Stage 1 is direct. Stage 2 changes a constraint so that the obvious stage 1
answer stops being good enough. Stage 3 adds a requirement that tests the structure chosen in stage 2.

### Timed online test: one stage

`level` is 1 (about 25 minutes) or 2 (about 40 minutes). Both languages, always with a large test.

### Debug and code review: one stage, then a change to review

The single stage is the debugging part, about 12 minutes. Its `prompt` says what the program should do
and what was reported, as a symptom and never as a cause.

- `broken.py`, `Broken.java`: 40 to 90 lines of realistic code with **one** bug. At least one visible example fails and
  others pass. The bug needs understanding, not proofreading. The two languages should have the same bug, or an
  equally hard one natural to the language. `starter` is not needed.
- `ref.py`, `Ref.java`: the same program, fixed with a small edit.
- `simple.py` and `wrong/` as above. Include a tempting patch that hides the symptom only.

`review` in `problem.json` is a separate change that a colleague wants to merge, about 15 minutes:

```json
"review": {
  "title": "pricing/vwap: average over a window",
  "context": "What the change is for, and the rules it must keep. Everything needed to judge it.",
  "file": {"python": "pricing/vwap.py", "java": "Vwap.java"},
  "entry": {"python": "vwap", "java_class": "Vwap", "java_method": "vwap"},
  "diff": {"python": [[" ", "def vwap(...):"], ["-", "    old"], ["+", "    new"]], "java": [...]},
  "issues": [
    {"title": "Divides by zero in a quiet window", "severity": "must", "why": "One or two sentences on the effect.",
     "lines": {"python": [5, 6], "java": [7]},
     "case": {"args": [[], 0, 10], "expected": null}},
    {"title": "...", "severity": "should", "why": "...", "lines": {...}, "argument": "Why it matters, when no test can show it"}
  ]
}
```

- `diff` is 15 to 45 lines, marked `" "`, `"-"` or `"+"`. `lines` count from 1 through all of them.
- `change.py`, `Change.java`: runnable code containing every line on screen except the `-` ones. Extra
  scaffolding is fine.
- `fixed.py`, `Fixed.java`: the corrected version.
- Three to five `issues`, most serious first, mixing correctness, cost and operations. At least two need a `case` that
  `fixed` passes and `change` fails in both languages. The others need an `argument`. No style nits.
- Do not plant an issue the reader cannot judge from the diff and `context`.

## System design

No stages and no code. Fields:

| Field | Meaning |
|---|---|
| `prompt` | Two or three sentences, deliberately open, as an interviewer would say it |
| `opening` | The first question |
| `facts` | At least eight answers the interviewer gives **only when asked**: `{"ask": "How many clients?", "answer": "200, in one data centre."}` |
| `probes` | At least six pushback questions, each `{"when": "They choose TCP to each client", "ask": "One client stops reading. What happens?"}` |
| `hints` | At least four, ordered as the talk usually goes |
| `numbers` | At least three estimates in the model answer: `{"label": "Outgoing bytes per second", "expr": "50000 * 100 * 200", "value": 1000000000, "unit": "B/s"}`. Plain arithmetic, and inputs must match `facts`. |
| `checklist` | Ten to fourteen points, each `{"area": ..., "point": ...}`, covering all of `requirements`, `numbers`, `design`, `failures`, `trade-offs` |

`model.md` is 500 to 900 words: the questions worth asking, the numbers, the design, what breaks, and the
alternatives it rejects with reasons.
