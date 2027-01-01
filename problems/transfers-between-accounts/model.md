# Model answer

**What happens: a deadlock.** One thread moves money from A to B and locks A. At the same moment another thread moves money from B to A and locks B. Now the first waits for B and the second for A. Both wait for ever, because waiting for `synchronized` has no time limit and cannot be interrupted.

It is rare because both threads must be between the two locks at the same time. Later transfers that touch A or B wait too. These accounts are busy, so soon every thread of the service is stuck.

**Proof.** Take a thread dump with `jstack` or `jcmd <pid> Thread.print`. It reports a deadlock between ordinary threads, and names the threads, the locks and the lines.

**The repair.** All code that needs two accounts locks them in the same order, whatever the direction of the money:

```java
Account first = from.number < to.number ? from : to;
Account second = first == from ? to : from;
```

The numbers are unique, so there are no ties. For five accounts, sort them and lock in that order. If both accounts are the same, a thread takes a lock that it already holds, which is allowed.

**The log.** `log.moved` runs while both locks are held. If it waits for the network, everybody waits. If it needs a lock whose owner wants an account, that is a new deadlock. So call it after both blocks. Log lines can then arrive out of order, so number them while the locks are held if that matters.

**Other ways.** In each of them, the code that reads two accounts must change too. Otherwise it sees money on its way.

- `ReentrantLock.tryLock` with a time limit: on failure release everything, wait a random short time, try again.
- One lock for all accounts: simple, and often fast enough, because a transfer is very short work. Measure it.
- One thread that owns all accounts and takes transfers from a queue.

Locking one account at a time breaks the rule, because the money is missing in between.
