# Overnight jobs

Runs the firm's jobs between the close and the next open: loading prices, calculating risk, writing reports. A job
*needs* other jobs when it reads what they wrote. The board decides which job may start, keeps track of what failed, and
knows what has to run again after a correction.

The board does not run anything itself. Machines ask it for work, run the job, and report how the run ended. Each start
of a job is a new *run* with its own number. A job can have many runs in one night, one after the other. What a
successful run writes is the *output* of its job.

Everything is in memory and single-threaded.

## Calls

| Call | Meaning |
|---|---|
| `JobBoard()` | Starts without jobs |
| `add(name, needs)` | Adds a job that needs the named ones, each given once. Returns false, and adds nothing, if the name is taken or a need is unknown. Jobs can be added at any time. |
| `next()` | A machine asks for work. Starts a run and returns it as `"<run> <name>"`, or returns null if no job is ready. Runs are numbered 1, 2, 3 and so on, across all jobs. |
| `done(run)` | The run has succeeded. Returns false, and changes nothing, if no run with this number is going on. |
| `failed(run)` | The run has failed. Returns false, and changes nothing, if no run with this number is going on. |
| `rerun(name)` | Somebody asks for another run of a job, for example because a file was corrected. Returns false if the job is unknown. |
| `state(name)` | `waiting`, `ready`, `running`, `done` or `failed`, or null for an unknown name |
| `counts()` | The number of jobs that are waiting, ready, running, done and failed, in this order |
| `failures()` | The names of the failed jobs, in the order added |

## Files

- `job_board` / `JobBoard`: the calls above
- `job`: one job and its last result
- `jobs`: all jobs, in the order added
- `runs`: the runs that are going on, and what happens when one ends
- `status`: works out the state of a job. In Java, the states themselves are in `State`.
- `picker`: chooses the job for the next machine
- `clock`: gives every event of the night its own time

## Rules

1. **Needs first.** A job may start only when it is ready, and so only when all jobs that it needs are done.
2. **Order.** Of the ready jobs, the one added first starts first.
3. **What counts.** A job's *result* is its last run that has ended, whether it succeeded or failed. The result counts
   only as long as both of these hold: nobody has asked for another run of the job since that run started, and the
   output of every job it needs is the same as when that run started.
4. **Outputs.** A successful run writes a new output. It replaces the old one even if the result does not count. A failed
   run leaves the old output as it was.
5. **No stopping.** A run that has started goes on until it is reported, whatever happens to other jobs. A job never has
   two runs at the same time.
6. **States.** The first of these that applies is the state of a job. It is `running` while it has a run. It is
   `waiting` while a job that it needs is not done. It is `ready` if it has no result that counts. Otherwise it is
   `done` or `failed`, as its result says. So a failed job starts again only after a request or a new output.
