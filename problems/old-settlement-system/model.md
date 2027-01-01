## Short answer

To the manager: "The old system speaks its own dialect. Either one person translates at the door, or everybody in the new house learns the dialect. If it stays for years, I would pay for the translator. First I would list the fields we need for the first release and check what they mean. Then I can tell you whether a smaller first step is possible, before you commit two weeks."

## Reasons

The names are the smaller problem. The **meanings** are the larger one. Suppose one status code stands for two situations, and the difference is hidden in another field. Without a layer, each part of the new service that reads the status has to know this, and one may get it wrong. With a layer, it is written and tested once.

It also gives one place to record what the old system sent, to refuse what we do not understand, and to put a false version in tests.

## The case against

The layer is code that must be kept. A new field often has to be added in several places. A mistake in the translation is a new kind of fault, and during an incident people must read both sides. It is hard to justify when the service uses three clear fields, when the old system goes away in six months, or when the same people own both and can change them together.

## Example

`TRDSTAT2` is 7 for a cancelled trade. For trades before 2015, 7 means corrected. A report written straight against the old field counts corrections as cancellations. In the new service there should be two words for two things, and a status that is neither should stop at the door with an alert.

## Sounds right, is false

- **"With a layer, we can replace the old system by changing one file."** Names and formats can be hidden. Behaviour often cannot. If the old system answers only once a night, the new service has probably been built around that.
- **"Any wrapper protects us."** One that passes `TRDSTAT2` on under the same name and meaning adds a step and hides very little.

## Fact and judgement

Whether a field has two meanings can be checked, in the data and with the people who run the old system. Do that before anyone builds. Whether two weeks pay off is judgement. It rests on two estimates: how long the old system stays, and how many places will read its data.
