# Requirements (owner's answers, 2026-12-31)

| Topic | Decision |
|---|---|
| Screen | One local browser page: problem, editor, tests, clock, interviewer chat |
| Talking | Typed only. No voice planned. |
| Improve | Explaining, Java/Python/C++ fluency, quant-specific work |
| Rounds | Live coding 45 min, timed online test 75, debug/code review 30, system design 45 |
| Delivery | All four rounds in one release |
| Engine | The user's signed-in agent, driven in the background. No API key. |
| Agents | Any agent, accepting delays |
| Editor | Syntax colours and indentation only. Running code is allowed. |
| Problems | 24 checked problems (6 per round) plus a generator whose output must pass checks |
| Languages | Java, Python and C++ (C++ added 2026-12-31 by the owner, for this release) |
| When stuck | A pointed question; real hints only on request, and they count against you |
| Interrupting | At natural moments (run, submit, stage end, long quiet), never while typing |
| Afterwards | Verdict, evidence-based review, tutoring on misses, model answer |
| Level | Senior (5+ years), strong pushback |
| Firms | Shipped problems stay generic. Company search can shape a single session. |
| Machines | Mac and Windows equally |
| History | Per machine; avoids repeats and brings back past misses |
| Design round | Chat plus a notes page |
| Timed test | Two problems per test |
| Antigravity | A few test runs allowed, for this project only |
| Generator scope | All rounds. System design and code review are labelled "not fully checked". |
| Generated code | Filter blocking files, network and other programs, in an empty folder. No Docker. |
| Search online | Find questions by company or topic. Pick "as found" or "fresh variation" per question. |
| Company search | Questions plus a short sourced brief, with an offer to match the session to it |
| Paste my own | Supported for every round |
| Preparing them | Prepare and check first, then start. If checks fail, say so and offer an untested session. |
| Keeping them | Only on that computer. Never added to the public repo. |
| Repo | Public. The page hides solutions until the debrief. |

Measured on a Linux box, one-line replies, 3 tries each: Claude Code headless about 2 s (first text
about 1 s). Codex exec 17-29 s.

## Fifth round, added 2026-12-31 by the owner for this release

**AI-assisted coding, 60 min.** A small multi-file repo with failing tests, an assistant that helps, and an interviewer.
Everything below is our default, stated to the owner and open to change:

- Three tasks: fix the bugs, add a feature, make it fast without breaking the README's rules.
- The assistant sees only the files the candidate shares. It proposes diffs; the candidate accepts or rejects each.
- Hidden tests judge each task. The review rates understanding, leading the assistant, checking its work and explaining.
- Six problems, so 30 in all.
- Rubric ideas from `azizu06/ai-coding-interview-practice` (MIT), credited in the README.

## C++, added 2026-12-31 by the owner for this release

A third language for all 24 coding problems, in every coding round. C++20, compiled with `g++` or `clang++`. Java and
Python keep working on a computer without a C++ compiler. Our defaults, open to change:

- A question written by the agent is prepared in Python plus the language the candidate chose, not in all three.
- On Windows we support `g++` and `clang++`, not Visual Studio's own compiler.

## Without an AI agent, added 2026-12-31 by the owner

All rounds with shipped problems must work with no agent and no internet. Follow-up questions and hints are the prepared ones. Only the
timed test gets a verdict. The debrief becomes the candidate's own review: their work beside the model answer, and the checklist to tick.
What they leave open comes back later. A saved session can get its AI review once an agent is available.

## User testing before publishing, added 2026-12-31 by the owner

After the build, nine simulated users go through every part in the real page: installing, all five rounds, generating, pasting,
searching, the debrief and the tutoring. Codex, Claude Code and Antigravity play three each. Between them: a strong, a stuck and an
overconfident candidate, a first-time installer, someone pasting a question, someone searching by company, a C++ user, someone in
the AI-assisted round, and someone who refreshes, quits midway and tries to break things. One of them also does every round with no agent. Every problem they report is checked
before anything is changed. Antigravity may be used for this beyond "a few test runs".

A question given to the agent in the chat opens the page with that question filled in (`start --question`).

## Mac app, added 2026-12-31 by the owner

An app that is built on the user's own Mac by `install.py --app`, not a download, so that it needs no paid Apple account. It is a window
around the same page and the same server. The browser version stays. It finds the tools that the user's terminal finds, and closing it
keeps the work, as closing the tab does.

## A bigger question bank, added 2026-12-31 by the owner

66 questions are too few. The bank grows in batches, and each batch is checked and released before the next one:

1. **30 coding problems:** 18 for the timed test and 12 for live coding. About half are well-known problems, marked "Classic".
2. **24 language questions**, eight for each language.
3. **A Discussion round,** see below. The owner moved it forward on 2027-01-01.
4. **16 more:** 6 debug and review, 6 system design, 4 AI-assisted.

All four batches were built by 2027-01-01: 172 questions in all.

Well-known questions may come from any public list, with or without a licence. They are told in our own words, with our own tests and
answers. Text and code are copied only where the licence allows it, and then credited.

## Discussion round, added 2026-12-31 by the owner, built 2027-01-01

A seventh round: the interviewer talks through open questions about building software, and asks why. No code. The starting point is the list
of about 200 questions in `arialdomartini/Back-End-Developer-Interview-Questions` (GPL, so used for ideas and worded by us). Our defaults,
open to change:

- Topics: design patterns, code design, languages, databases, distributed systems, concurrency, security, testing and delivery, and working
  in a team. Questions that suit senior and trading roles come first. Those about the web, or that only ask for an opinion, are mostly left out.
- 36 questions to start with. A session lasts 30 minutes and has four, about different subjects where it can, each with follow-ups prepared in advance, so that the round also works without an agent.
- There is rarely one right answer. The review rates clear reasoning, naming the costs of a choice, a concrete example, and correct facts.
- Every question has a page that explains the topic, as in the other rounds.
