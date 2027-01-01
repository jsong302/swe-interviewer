## Short answer

I would merge small pieces into the main line every day or two, with the new way of counting switched off. Then ten other people work with the change while it grows, and we find most clashes one at a time. This needs quick tests that we trust, and discipline with the switch. Without these I would take the branch, and bring the main line into it every day.

## Reasons

- **Fact:** for ordinary text files, Git's default merge compares lines and not their meaning. If one person renames a function and another adds a call to the old name in a different file, there is usually no conflict, and the program is broken.
- **Fact:** bringing the main line into the branch shows the two engineers what others did. It does not put the two engineers' work into anybody else's copy. Others can look at a shared branch and test it, but they have to decide to do so.
- **Judgement:** the work of joining grows faster than the time spent apart, because each side builds on things that the other has changed.
- **Judgement:** small pieces get a better review than 6,000 lines in the last week.

## The case against

Unfinished code in the main line is not free. A forgotten check of the switch makes it live. Shared code, new libraries and changed tables can take effect even when the switch is off. Reviewers see forty pieces and may never see the plan, so it has to be written down first. If the work is cancelled, it must be taken out again. A branch is better for a trial that may be thrown away, for contributors who are not yet trusted, and for products that maintain several released versions.

## An example

The two engineers first put an interface in front of the present counting code and merge that. Then they add the new code behind it. In production both count, and only the old result is used. A daily report lists the differences. The last merge only changes which result counts, and it is a few lines long.

## What sounds right and is false

- "No conflicts, so the merge is fine." See above. It takes building, testing and reading the result to find out.
- "We merge automatically and run tests on every branch, so we find clashes early." Tests on one branch say nothing about another branch, unless somebody tests the two together.
