# Model answer

## Short answer

I would use the relational database that we already run, with one table: client, kind of setting, version, and the content as JSON. I assume that most reads fetch the settings of one client, and I would check that. Both kinds of store do this well. So the deciding point is what we can run safely, not the shape of the data. With a team that already runs a document store well, I could decide the other way.

## Why

**How it is used decides.** "All settings of client 17" is a lookup by key. The harder question is "who has an alert on this share?". A relational database answers it with an index on a column. MongoDB can index a field inside a list in each document. A plain key-value store may need a second table, turned the other way round. So compare products, not labels.

**No fixed shape is half true.** The program expects a shape. If the store does not check it, our code must check what it writes, and some layer must cope with every old shape that is still stored. So store a version number, and convert old entries when they are read or in one go.

**A mix is normal.** PostgreSQL can store JSON in a `jsonb` column and index what is inside. Alerts, which others search, get proper columns. Layouts, which only the screen reads, stay as one piece. One warning: an update locks the whole row, so do not put everything about a client into one huge entry.

**Another database is another thing to run:** backups that somebody has restored, upgrades, access rights, and people who know it at night.

## The case against

A document store keeps what belongs together in one place, and many are built to spread over several machines. With very many clients, simple lookups by key and a managed service, it is a good choice. Which weighs more is judgement.

## An example

A team stores all settings of a client as one piece of text. Then the alert service must ask, for every price, who cares about this share. Every question reads every client. Storing was easy. The price showed at the first new question.

## Sounds right, but false

- "Document stores have no transactions." MongoDB and DynamoDB both offer them across several items, with limits and a cost.
- "Without a schema there are no migrations." They move into the program.
