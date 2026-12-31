## Questions worth asking

Which readers need every update, and which need only the current value? How late may each be? What should a strategy do when its view is incomplete? How do the exchanges number and repeat messages? The answers split the problem in two: strategies need everything, in order, in 20 microseconds; screens need a recent picture over a narrow link.

## Numbers

- A burst is 3,000,000 × 64 bytes, or 1.54 Gb/s. That fits a 10 Gb/s card once. Sent separately to 15 servers it is 23 Gb/s, which does not.
- The busiest channel gets 300,000 messages a second, so one core has 3.3 µs for each.
- The path is about 2 µs in, 1 to decode, 2 out, 1 through the switch, 2 in again and 1 to hand over: 9 µs. The other 11 µs is room for a queue of about ten messages.
- Office link: 500 screens × 100 instruments × 10 updates a second is 256 Mb/s, over the allowance. One copy of every instrument at that rate is 102 Mb/s, however many screens there are.

## Design

**Handlers.** Two servers each read both exchange lines for all 40 channels, with channels spread over several cores. For each channel a handler takes whichever copy of the next number arrives first, translates it, and sends it by multicast. The output keeps the exchange's channel and message number. So the two handlers produce the same stream without talking to each other. Messages are packed together only if they are already waiting.

**Strategy servers.** One receiver per server listens to both handlers, drops repeats by number, and writes each channel into a ring in shared memory. Receiving both streams costs 3.1 Gb/s. Strategies read the rings at their own pace and skip instruments they do not follow. The writer never waits. A 1 GB ring holds about 5 seconds of burst.

**State service.** Two machines follow the streams and hold the current state of every instrument, each marked with a message number, plus the last minute of messages. A new or damaged reader loads state at number N and applies messages after N.

**Screens.** A small process keeps the newest whole record per instrument and, every 100 ms, sends those that changed to a relay in the office. The relay checks who may see what, logs it for the audit, and sends each screen its own instruments every 100 ms. Worst delay is about 100 + 10 + 100 = 210 ms. Day high, low and volume are kept at the source as running values, so skipping updates never loses them.

**Recorder.** It reads a ring on its own server, like a strategy.

## What breaks

- **A gap on both exchange lines.** A receiver sees a hole in the numbers and waits a few tens of microseconds for the other handler's copy. If neither has it, the message could be for any instrument on that channel, so the whole channel is marked uncertain and strategies stop trading those instruments. The handlers ask for a replay (50 ms). If that fails, the next full state is at most 500 ms away. Both fit in one second.
- **A gap inside the building.** The same check finds it, and the receiver asks the state service on a separate connection. On a quiet channel no later number would reveal the hole, so handlers repeat the latest number every few milliseconds. Most repairs need one channel, about 1 MB. If all 15 servers need everything, one machine needs 0.48 s, so two machines share it and requests are spread out.
- **A stalled strategy.** After three seconds its next message is still in the ring, but it is old, so it must catch up before it trades. After a longer stall the ring has moved past its place: it marks itself uncertain and reloads. Nobody else notices.
- **A dead handler.** The other stream is already flowing, so there is no switch-over.
- **A slow screen.** Its unsent records are replaced by newer ones, so its backlog cannot exceed 100 records.

A strategy that insists on seeing later messages during a gap can have them, clearly marked. The default is to stop.

## Alternatives rejected

- **A connection per reader.** Reliable and simple, but the bytes do not fit, and one slow reader forces a choice between unlimited memory and delaying others.
- **A durable message broker for everything.** Good for the recorder, but writing and acknowledging spends the 20 µs budget to protect data that is worthless a second later.
- **Every server decodes the exchange lines.** This saves about 5 µs and is reasonable for the fastest few strategies. It puts four formats and their recovery on 15 servers, so it is not the default while 9 µs is enough.
- **Fast feed to screens.** 1.5 Gb/s does not fit a 200 Mb/s link, and nobody can read it.
