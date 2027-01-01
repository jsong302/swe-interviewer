## Questions worth asking

What does the tick promise? Where does order matter? What must a device see after a week away? The stored conversation is the truth, and live sending is only a faster way to see it.

## Numbers

- 2 billion messages a day is 69,000 a second at the peak. They reach 417,000 people a second.
- A year on three copies is 657 TB. I take 96 storage servers, 68% full. One copy for each receiver would be 3.9 PB.
- Reading changes 104,000 read positions a second, and writing changes the sender's own. With messages and three copies, that is 7,600 writes a second for each server, of 20,000. Space decides.
- 90 connection servers, 30 in each data centre. If one centre is lost, the others hold 167,000 connections and make about 20,000 sends a second each, of 50,000.

## Design

**Saving.** Conversations are spread over the storage servers by id. Each has a leader, which gives every message the next number in it, and two followers, one copy in each data centre. The tick means that two of the three copies have it, so any one data centre can be lost. In many storage products this number is a setting. With only one, a takeover can lose a message.

**Sending twice.** The device gives each message a random id, stored with it and unique within the conversation. A repeat gets the number of the first attempt.

**Live path.** A device keeps one open connection. A map in memory says which connection server holds which device: 10 million × about 100 bytes = 1 GB. It gets 600,000 small operations a second, so I split it over 15 servers. A delivery process reads each leader's saved messages in order and passes them to the right servers. It takes about 100 ms up, 10 ms inside and 100 ms down.

The device confirms each message. Without a confirmation within 5 seconds, the server closes the connection. The delivery process saves its position, so a crash repeats a few messages, and devices drop numbers they already have. If the live stream skips a number, the device asks for it before showing what follows.

**Catching up.** A device is first registered in the map. Only when the map has confirmed that, it asks what it missed. What was saved before the question is in the answer. What was saved later finds the device in the map. An old leader must not answer, so a leader needs a short lease from a majority, and a new one waits until the old lease has ended.

For each conversation, the device says up to which number it has everything. Newer messages beyond a gap do not move that number. We read the person's list of conversations and ask each leader for its latest number, count and last message, all in memory. That is 40 small reads. The 3,000 unread messages are fetched only when a conversation is opened, newest first. The device remembers which range is still missing.

**Read position.** For each person and conversation, keep the highest number read or written. A lower one that arrives late is ignored. Other devices take the sender's position from the message itself. Each entry also carries a count of real messages so far. The unread count is the latest count minus the one at the read position. A new member starts at their joining. Changes go live to the person's other devices and, between two people, to the other person. Positions are stored by person, because the busiest group makes 25,000 changes a second, too many for one leader. A group's list of readers is collected on request.

**Members.** Joining and leaving are numbered entries in the conversation. If Ana is removed at 900, 899 is hers and 901 is not. Whoever sends to devices applies these entries in order with the messages, and checks the members at that number. History and pushes follow the same rule.

**Very large groups.** For 5,000 members at 20 messages a second, finding each person is 100,000 lookups a second. Above 200 members, a connection server registers once for the group when it holds a member, before that member catches up. If it misses a number, it stops sending for that group until it has the entry. Each message then needs at most 90 sends between servers. A server without members would miss the first join. So every join is added to the person's list of conversations, then sent to their own devices through the map until confirmed. Their server registers for the group and catches up from that number.

**Phones.** If the person is not using any device, push at once. If they are, wait 30 seconds and check the read position. Opening the app catches up, so a lost push costs only time.

## What breaks

- **A connection server dies.** Its devices connect elsewhere and catch up.
- **A data centre dies.** Devices expect a sign of life every 10 seconds, so 3.3 million soon notice. Each first waits a random time of up to 40 seconds. With the usual traffic that is 97,000 new connections a second, and the other 60 servers can accept 120,000. Their 40 reads each take 61% of what the other 64 storage servers can answer.
- **A leader dies.** A follower with every confirmed message takes over within seconds. Devices simply send again.
- **Part of the map is lost.** Connection servers renew every entry once a minute, in batches. If an entry was missing, they register the device again and tell it to catch up. So even the last message of a conversation is at most about a minute late, never lost.

## Alternatives rejected

- **A copy in each receiver's inbox.** One read shows everything new, but it costs 417,000 entries a second, and 5,000 for one message in a large group.
- **Order by time.** Clocks differ, above all on phones.
