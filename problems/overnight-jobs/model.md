# Model answer

**Understand first.** A result counts if it was built from what is there now. So the moment that matters is the start of
a run, when it reads its input.

**Bug 1, in `runs`.** The end of a run sets `builtAt` to the time of the end. A run that started before the correction
and ended after it then looks newer than the corrected prices. The fix is to note the time at the start of each run and
to copy it when the run ends. The same fix repairs a request that comes while the job is running.

**Bug 2, in `picker`.** The picker has its own rule. It asks whether the last run of each need has succeeded, and not
whether the need is done. Take three jobs in a row, where the last has not run yet. A request for the first makes the
second wait, but the picker starts the third. The fix is to ask `status` for a job that is ready. Checking only the
results of the direct needs is not enough, because a need can itself be waiting.

**Digest.** Times cannot answer the new question. An output can change and change back, and the old result counts again.
A version number that goes up with each change fails for the same reason. Each run must remember the output of every
need at its start. A result counts if these are equal to the outputs now. `done` writes an output that equals no other.
A request stays a separate check, because the digest may be equal.

**Speed.** `next`, `counts` and `failures` look at every job, and each job asks its needs, which ask theirs. Store the
state in each job, and the jobs of each state in a set sorted by the order added. Python's library has no sorted set.
There, a heap holds the jobs that became ready, and old entries are dropped at the top. One `next` may drop many, but
each only once. The few failed jobs are sorted when asked for.

After each event, work out the state of that one job from its own fields and the stored states of its needs. Only if it
became or stopped being done can the jobs directly behind it change. Visit those next, and so on.

The order of the visits matters. A job can be reached along a short and a long way. If it is visited once and too early,
its state stays wrong. Jobs are added after everything they need, so the order added is right.

The cost of an event grows with the number of jobs whose state changes and their links.

Two shortcuts break rules. A plain list of ready jobs can hold one that is waiting again after a request. And jobs do
not become ready in the order added, so first in, first out is wrong.

**Said out loud.** "Let me test an output that goes from one value to another and back."
