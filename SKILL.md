---
name: swe-interviewer
description: Opens a mock software engineering interview in the user's browser, with an editor, hidden tests, an interviewer and a scored review. Use when the user wants a mock interview, interview practice, a timed coding test, a system design or code review drill, questions about Java, Python or C++, a discussion about building software, practice with an AI-assisted coding round, or gives a question they want to be interviewed on.
---

# swe-interviewer

A page on the user's own computer runs the whole interview. Your job is to open it, then step back. The page asks a coding agent
such as you for the interviewer's words by itself.

## Open it

Run this from any folder, where `SKILL_DIR` is the folder that holds this file. On Windows use `py -3` in place of `python3`.

```
python3 SKILL_DIR/run.py start --agent YOU
```

`YOU` is `claude`, `codex` or `agy`, whichever you are. If you are another agent, leave `--agent` out.

- If it says that your own command was not found, the page still works with another agent or without one. Tell the user which.
- **Run it outside your sandbox.** It starts a small local server, opens the browser and starts an agent in the background. If you
  cannot, give the user the command and ask them to run it in a terminal.
- On a Mac where the user has added the app, the page opens there and not in the browser.
- It prints an address and returns at once. The server stops by itself some time after the page is closed. Running the command again
  reopens the same page, and an interview in progress continues.
- Give the user the address. It works only on this computer and holds a secret, so do not post it anywhere.

## When the user gives you a question

Save their question, word for word, in a temporary UTF-8 text file, and add `--question FILE`. The page opens with it filled in. They choose
the round and the language, and the question is turned into a full problem and tested before the interview starts. Do not solve it,
comment on it or improve it first.

## While they practise

- Never open anything in `problems/`, `tests/` or `~/.swe-interviewer/`, and never describe a problem or its solution. That would spoil it.
- If they ask you for help during an interview, point them to the hint button. Help outside the page would not be counted.
- After the review they may ask you about it. Then you may read that session in `~/.swe-interviewer/sessions/`.

## If something does not work

`python3 SKILL_DIR/run.py doctor` checks Python, Java, C++ and the signed-in agents, and says what to install. Only Python is required:
each other language needs its own tools. `python3 SKILL_DIR/run.py stop` stops the server.
