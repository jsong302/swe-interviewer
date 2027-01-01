# Model answer

**Who runs what.** Without an executor, `supplyAsync` and `runAsync` normally use `ForkJoinPool.commonPool()`. In OpenJDK, parallel streams use it too. By default it aims at one thread fewer than there are processors: 15. `thenApply` and `thenAccept` have no fixed thread. Usually the thread that finished the step before runs them. If that step is already done, it can be the thread that adds them. So `send` may block the thread that reads orders.

**What happened.** With slow answers, 15 waiting calls fill the pool. It need not add threads for them. A heartbeat must wait until a thread is free. The parallel sum still finishes, because the calling thread works on it too, but almost alone.

**The test machine.** With one or two processors, the pool aims at one thread by default. Up to Java 24, `CompletableFuture` then starts a new thread for each task instead. No heartbeat waits behind a risk call, but nothing limits the threads. From Java 25 it uses the common pool there too. Then a single slow call can hold up every heartbeat. A container limited to two processors usually counts as such a machine.

**The change.** Give blocking calls their own executor, and pass it to every step that blocks:

```java
supplyAsync(() -> remote.limit(client), riskCalls)
    .thenAcceptAsync(limit -> sendIfAllowed(order, limit), sends);
```

Bound the threads and the queue, and decide what happens to an order when the queue is full. Heartbeats get a thread of their own. Set a time limit inside the network client. `orTimeout` only completes the future: the blocked thread stays blocked.

**Virtual threads.** An upgrade to Java 21 alone changes nothing, because the common pool keeps its ordinary threads. Passing `Executors.newVirtualThreadPerTaskExecutor()` helps: waiting virtual threads normally give back their real thread. In Java 21 to 23 it does not do so inside a `synchronized` block. Java 24 cured that. Virtual threads do not make the sum faster. They also limit nothing, so protect the risk service with a `Semaphore`.

**In production.** A thread dump shows the `ForkJoinPool.commonPool-worker` threads inside `limit`.
