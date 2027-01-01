# Model answer

**Three ways to start a worker**

- **fork**: the child begins as a copy of the parent. It has its variables as they were then, and its open files and sockets.
- **spawn**: a fresh interpreter starts and imports the program. What `main` did is missing.
- **forkserver**: a separate server process is started once, and forks on request. It may have loaded the program, but what `main` did is missing here too.

**The defaults**

| | up to 3.13 | from 3.14 |
|---|---|---|
| Linux | fork | forkserver |
| macOS (since 3.8), Windows | spawn | spawn |

From 3.14.9, Linux falls back to spawn if no temporary directory is writable.

**The `KeyError`.** Without fork, `limits` is the empty dict from loading the program. After repairing that, `journal` would still be `None`.

**The hang.** A fork copies all memory, but only the thread that called it. If `say_alive` holds `journal_lock` at that moment, the child gets a locked lock and no thread to release it. Since 3.12, Python gives a `DeprecationWarning` if it detects several threads. It is hidden here by default.

**The repair**

- Choose the method: `multiprocessing.get_context("spawn")`.
- Pass the desk and its limit as arguments. They are pickled, so a `threading.Lock` or an open file cannot be passed.
- `journal_lock` only works inside one process, even after a fork. Send all lines through a `multiprocessing` queue to one writer, or let every writer use one lock from the same `multiprocessing` context.
- Keep `if __name__ == "__main__"`. Without it, loading the program for a worker would try to start workers again, and Python stops that with a `RuntimeError`.

Asking for `fork` brings back the limits and the hang. If you must fork, do it before starting any thread.

**The database connection.** After a fork, all processes hold the same socket. Their requests can mix, and one may read another's answer. Open one per worker.

**The cost.** A spawned worker starts slowly, and large data must be sent or loaded again. A forked one shares memory until somebody writes to it.
