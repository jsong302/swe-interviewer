# Writing a problem

One folder per problem: `problems/<id>/`, holding `problem.json` and the files below. A problem is
only offered once every check passes:

```
python -m swei check problems/<id>          # one to two minutes
```

`tests/fixtures/stale-quotes/` is a complete live-coding example. Read it first.

## Rules for every round

- **Fresh.** Do not copy or lightly reword a known question from any firm, site or book. Set it in
  trading systems, and make the setting matter to the solution. Name no real firm.
- **Or a classic, and marked as one.** `"classic": true` is for a problem that everybody asks, such as a cache with a limited size. The
  idea may be well known. The wording, examples, tests and code are still our own, never pasted from a site, book or repository, and any
  source that helped is credited in the README. A plain setting is fine. Everything below still applies.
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
| `round` | `live`, `test`, `review`, `design`, `assist`, `language` or `talk` |
| `title` | Two to five words, sentence case |
| `about` | One sentence of at most 110 characters for the list of questions: what is built or found out, never how |
| `topics` | Two to five from: Java, Python, C++ (these three only for `language`), Data structures, Algorithms, Object-oriented design, Performance, Concurrency, Networking, Databases and storage, Distributed systems, System design, Debugging, Code review, Large codebases, Parsing text, Numbers and rounding, Software design, Testing and delivery, Security, Working in a team (the last four mostly for `talk`). The most important first |
| `classic` | Optional, `true` for a well-known problem. The page shows it. |
| `checklist` | At least three things a strong candidate does. Shown only at the debrief. Each is one observable behaviour. A point that only makes sense in some languages is `{"point": ..., "languages": ["java", "cpp"]}`. For `design`, see below. |

`model.md` is the model answer, shown at the debrief: the idea, why it works, its cost, the traps, and what
a strong candidate would say out loud. 200 to 500 words, plain Markdown. Do not paste the reference
code, because the page shows it next to the text.

## Coding rounds (`live`, `test`, `review`, `assist`)

More `problem.json` fields:

| Field | Meaning |
|---|---|
| `entry` | `{"python": name, "java_class": Name}` for a class, plus `"java_method": name` for a function: a static method in Java, a free function in C++. C++ uses the same class, method and function names as Java. Method names are camelCase in every language, so one test case drives them all. |
| `limit_ms` | `{"python": n, "java": n, "cpp": n}`: how long the one large test may take. References must finish in half of it. Leave it out when no stage is about speed. Keep limits at 1000 ms or more for Python and 500 ms or more for Java and C++, so a slower laptop still passes. Compile time does not count. |
| `tol` | Tolerance for decimals. Leave it out for exact answers. Prefer whole numbers (ticks, cents). |
| `starter` | `{"python": code, "java": code, "cpp": code}`: signatures only, and it must compile. A signature for stage 1 only. |
| `stages` | A list, described next |

Each stage:

| Field | Meaning |
|---|---|
| `title`, `prompt` | The wording. Include limits on input size when speed matters. |
| `signatures` | `{"python": "...", "java": "...", "cpp": "..."}`: what this stage adds |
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
| `gen.py` | `gen(stage, rng)` returns one small random case every time it is called (stage counts from 1). `large(stage, rng)` returns one big case, or `None` when that stage is not about speed. Use only `rng` for randomness and import only the standard library. Random cases must reach every rule. |
| `ref.py`, `Ref.java`, `ref.cpp` | The reference solutions. **One solution covers all stages**: later stages add methods or input size, and never change what an earlier call returns. |
| `simple.py` | (For `language`, `simple` in the question's own language.) Slow, obviously correct, and written with a different idea from the reference, so that both are unlikely to share a mistake |
| `slow.py`, `Slow.java`, `slow.cpp` | Correct but too slow, one in every language when there is a time limit. First line `# stage: N` or `// stage: N`, the stage whose large test it must fail. Several are allowed: `slow2.py`. Not used for `review`. |
| `wrong/*.py`, `wrong/*.java`, `wrong/*.cpp` | At least three plausible mistakes a good candidate makes. First line `# stage: N` or `// stage: N`, the stage whose tests must catch it, without the large case. |

The page shows the reference at the debrief, so write it as good, readable, idiomatic code.

### Live coding: exactly three stages

About 12 minutes each. Stage 1 is direct. Stage 2 changes a constraint so that the obvious stage 1
answer stops being good enough. Stage 3 adds a requirement that tests the structure chosen in stage 2.

### Timed online test: one stage

`level` is 1 (about 25 minutes) or 2 (about 40 minutes). Every language, always with a large test and a slow answer that fails it. Nobody talks in this round, so
each `checklist` point must be something that the code or the candidate's own inputs can show.

### Debug and code review: one stage, then a change to review

The single stage is the debugging part, about 12 minutes. Its `prompt` says what the program should do
and what was reported, as a symptom and never as a cause.

- `broken.py`, `Broken.java`, `broken.cpp`: 40 to 90 lines of realistic code with **one** bug. At least one visible example fails and
  others pass. The bug needs understanding, not proofreading. Every language should have the same bug, or an
  equally hard one natural to the language. `starter` is not needed.
- `ref.py`, `Ref.java`, `ref.cpp`: the same program, fixed with a small edit.
- `simple.py` and `wrong/` as above. Include a tempting patch that hides the symptom only.

`review` in `problem.json` is a separate change that a colleague wants to merge, about 15 minutes:

```json
"review": {
  "title": "pricing/vwap: average over a window",
  "context": "What the change is for, and the rules it must keep. Everything needed to judge it.",
  "file": {"python": "pricing/vwap.py", "java": "Vwap.java", "cpp": "vwap.h"},
  "entry": {"python": "vwap", "java_class": "Vwap", "java_method": "vwap"},
  "diff": {"python": [[" ", "def vwap(...):"], ["-", "    old"], ["+", "    new"]], "java": [...], "cpp": [...]},
  "issues": [
    {"title": "Divides by zero in a quiet window", "severity": "must", "why": "One or two sentences on the effect.",
     "lines": {"python": [5, 6], "java": [7], "cpp": [6]},
     "case": {"args": [[], 0, 10], "expected": null}},
    {"title": "...", "severity": "should", "why": "...", "lines": {...}, "argument": "Why it matters, when no test can show it"}
  ]
}
```

- `diff` is 15 to 45 lines, marked `" "`, `"-"` or `"+"`. `lines` count from 1 through all of them.
- `change.py`, `Change.java`, `change.cpp`: runnable code containing every line on screen except the `-` ones. Extra
  scaffolding is fine.
- `fixed.py`, `Fixed.java`, `fixed.cpp`: the corrected version.
- Three to five `issues`, most serious first, mixing correctness, cost and operations. At least two need a `case` that
  `fixed` passes and `change` fails in every language. The others need an `argument`. No style nits.
- Do not plant an issue the reader cannot judge from the diff and `context`.

### AI-assisted coding: a small repo and three tasks

The candidate has 60 minutes, sees the README and all files, and steers an AI assistant that sees **only the files they
share with it**. We test whether they understand the code, ask for precise changes and check what comes back. So the repo
must reward reading: its rules live in the README and in how the files fit together, and a change that looks right in
one file can break a rule kept in another.

| File | Meaning |
|---|---|
| `repo/README.md` | What the program does, what each file is for (by name without extension), and four to six numbered **rules** it must always keep. All rules the tests rely on are here or in a task. |
| `repo/python/*.py`, `repo/java/*.java`, `repo/cpp/*.h`, `*.cpp` | Five to nine files (up to 14 in C++, where headers count), 200 to 450 lines in total per language, no file over 120. Flat: no folders, no packages. Python files must not share a name with a standard module. One class is the entry, and it works in memory. |
| `fixed/python/`, `fixed/java/`, `fixed/cpp/` | The complete program with all three tasks done. It holds every file name in `repo`, changed or not, and may add files. The size limits above are for `repo` only |
| `wrong/<name>/stage`, `wrong/<name>/python/`, `java/`, `cpp/` | At least three plausible mistakes, with every language used at least once: `stage` holds the task number whose tests must catch it, and the folders hold only the files that differ from `fixed`. One language per mistake is enough. Make them mistakes an AI assistant would make when it was not shown a file or a rule. |
| `slow/<name>/` | The same layout: correct but too slow for a task's large test, in every language |
| `simple.py` | One file, slow and obviously correct, written with a different idea |
| `gen.py` | As above, where `stage` is the task |

`entry` is `{"python": "OrderDesk", "python_file": "desk.py", "java_class": "OrderDesk", "cpp_file": "order_desk.h"}`, always a class.

`stages` are the three tasks, all visible from the start. Later tasks may add methods but never change what an earlier call
returns. Each has `title`, `prompt`, `signatures` and `examples`, as above. The examples are the repo's visible tests, so give each a
short `name` such as "Cancel frees the limit".

1. **Fix the bugs.** The repo has two separate bugs in different files. At least two visible tests fail and at least one passes. The
   prompt reports symptoms only. The task's tests use only what already works or should work.
2. **Add a feature** that must respect rules kept in other files. Its examples fail in `repo`.
3. **Make it fast** without breaking a rule. State the size and the time limit. The large test needs a better idea in more than one place,
   or the obvious speed-up breaks a rule.

`opening`, `hints` (at least four, in the order of the tasks) and `probes` (at least four) sit at the top level of `problem.json`. `starter` is not needed.
`checklist` covers understanding the code before changing it, precise requests, checking proposals against the rules, and the traps of this repo.

## C++

- C++20, standard library only, one that both `g++` 12 and Apple's `clang++` accept: no `std::format`, `std::jthread`, `std::expected`,
  `std::generator`, or floating-point `from_chars`. No macros except `#pragma once`, and no `#include <bits/stdc++.h>`.
- Write `long long`, never `long`, which is 32 bits on Windows. Pass `const std::string&` and `const std::vector<...>&`.
- File names are lowercase (`ref.cpp`, `wrong/off_by_one.cpp`). A single-file solution includes what it uses and has no `main`.
- JSON values map to `int`, `long long`, `double`, `bool`, `std::string`, `std::vector`, `std::array`, `std::pair`, `std::tuple` (for lists of mixed
  types), `std::map` or `std::unordered_map`, and `std::optional` (for `null`). Do not overload a method the tests call.
- Write what a strong C++ developer would write today: values and containers rather than `new`, `const` where it is true, no Java in disguise.
- When the point of a problem depends on the language (reference copies, object lifetime, map iteration order), use the C++ form of the same trap.

## Language questions

A short question about one language, answered in two to six minutes. An interview draws six, two of each kind, from those of the
candidate's language. It tests whether somebody who uses the language every day knows what it does and why, not trivia: choose behaviour that
causes real faults or real cost in trading systems, and that a senior interviewer would ask about.

| Field | Meaning |
|---|---|
| `languages` | Exactly one: `["java"]`, `["python"]` or `["cpp"]` |
| `kind` | `explain`, `predict` or `code` |
| `topics` | The language first (`Java`, `Python` or `C++`), then one to three others |
| `opening` | The interviewer's first words. It starts the candidate explaining, and does not repeat the prompt. |
| `hints` | Two or three, from a nudge to nearly the idea |
| `probes` | Three or four follow-ups that go deeper: why, what it costs, what changes under load, how they would find it in production. They must not reveal the answer. |
| `checklist` | Three to five points. Each is one thing a strong candidate says or does. |
| `prompt` | For `explain` and `predict`: the question. For `predict` it says in one sentence what the program is about, never where the surprise is. |

`model.md` is 120 to 350 words: the answer, the reason in terms of the language's rules, how it shows up in production, and how to avoid it.
Every claim must be true for all versions we support: Java 17 and later, Python 3.11 and later, C++20. Say so where versions differ.

- **`explain`**: a question to talk through. With `snippet.py`, `Snippet.java` or `snippet.cpp` when it is about given code, at most 45 lines, which must
  compile. Use this kind for faults that tests cannot show reliably, such as races.
- **`predict`**: `program.py`, `Program.java` (main class `Program`) or `program.cpp`, at most 40 lines, and `output`: exactly what it prints, two to eight
  short lines. The output must be the same on every run, system, compiler and supported version: no addresses, hash order, timing,
  unspecified or undefined behaviour. Two or more things to work out, not one trick. No comment gives the answer away.
- **`code`**: write a small piece, or fix a faulty one. One stage with `title`, `prompt`, `signatures`, `examples` and `edge` as above,
  and `entry`, `starter`, `gen.py`, `ref`, `simple` and at least three `wrong/` files, all in the question's own language. The starter
  compiles and fails the tests. For a fix, it holds the faulty code. The tests must fail for the language mistake the question is about. There is no slow
  answer. Solvable in five or six minutes. When a feature is driven by numbers and lists alone (a decorator, a smart pointer), the starter holds the few lines that connect it to the tests, and says so in a comment.

## Discussion questions

The round is called `talk`. An open question about building software, answered aloud in five to eight minutes, without code. An interview
draws four, about different subjects where it can: the first of the `topics` decides the subject. The question has no single right answer.
It shows whether somebody has made such choices and lived with them.

| Field | Meaning |
|---|---|
| `topics` | Two to four. The first is the subject. |
| `prompt` | The question, in one to four short sentences. Give a small situation or a claim to react to, so that a definition is not enough. |
| `opening` | The interviewer's first words. It starts the candidate talking, and does not repeat the prompt. |
| `hints` | Two or three, from a nudge to a side of the question they have not touched |
| `probes` | Four to six follow-ups, each useful whatever side the candidate took: what it costs, when it is wrong, an example they saw, how they would notice. Without an agent they are asked in this order. They must not reveal the answer. |
| `checklist` | Four or five points. Each is one thing that a strong candidate says, on either side of the question. None demands an opinion. |

`model.md` is 250 to 450 words: a short answer first, as a strong candidate would say it, then the reasons, the case against it, one concrete example,
and the statements that sound right and are false. Say which parts are fact and which are judgement. Every fact must be true.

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

`model.md` is 500 to 1,000 words: the questions worth asking, the numbers, the design, what breaks, and the
alternatives it rejects with reasons.
