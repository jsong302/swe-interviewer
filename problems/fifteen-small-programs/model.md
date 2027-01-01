## Short answer

"Before I say yes to a number, tell me what hurts. If it is waiting two weeks for a release, we can probably fix that without a split. If a heavy report can stop trading, I would separate reports first and check whether that helped. Fifteen services for eight people means about two for each of them to keep alive."

## Reasons

A split can buy three things: separate releases, failures that stay in one part, and machines chosen for each part. It is worth most when **several teams** wait for each other.

It is not free. An ordinary call inside a program costs very little. A call to another machine has to cross a network, often for a fraction of a millisecond even in the same building. It can also get no answer, and then you do not know whether the work was done. Changes that one database transaction kept together may now need a plan for when only half has happened. Monitoring, releases and security have to be arranged for each service.

## The case for a split

Large programs can become places where every change touches everything and a release needs everybody. Clear borders inside one program help, but people can cross them when in a hurry, unless a tool checks. A border between two programs is harder to ignore. If orders must be changed daily and risk needs weeks of approval, separate releases are worth a good deal.

## Example

A large report uses up the memory at 15:55, and order handling stops with it, because they share a process. Reports move to a separate machine, or to a process with a memory limit that leaves enough for orders. A separate process alone is not enough, because both would still share the machine's memory. It is one cut, and we can test it with a report that is far too large.

## Sounds right, is false

- **"One large program cannot grow with the load."** You can often run several copies behind a load balancer. What limits you then is often shared data.
- **"Small services make the code modular."** They make it separate. If fifteen services must be changed and released together, you have the old problem with a network in the middle.

## Fact and judgement

That a remote call can fail in more ways is fact. That eight people are too few for fifteen services is judgement, though a widely shared one. Good tools and very simple services could move the line.
