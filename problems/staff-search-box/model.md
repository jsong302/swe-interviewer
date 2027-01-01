## Short answer

The cause is not the quotation mark. It is that a value and a statement are mixed into one text, and the database cannot tell which part came from where. I would write the statement with a placeholder and hand over the name separately. That is usually less code than the cleaning, and it also finds O'Brien. "Only our staff" covers neither a stolen login nor text copied from a client's email.

## What is fact

- With a prepared statement and bound values, a value is not read as part of the statement.
- Drivers differ. For Python and PostgreSQL, the normal cursor of Psycopg 3 sends query and values separately. The older psycopg2 quotes the values and joins the two on the client's side. For this search, both take the name as a separate argument.
- Placeholders generally stand for values only. In PostgreSQL, for example, a table or column name cannot be passed like this. For sorting, compare the choice with a fixed list of column names.
- Removing quotation marks does nothing where the value stands without them: `WHERE account = 0 OR 1=1`. And by default MySQL treats a backslash inside a string as an escape, so a name that ends in one swallows the closing quotation mark.
- A library that writes SQL helps as long as values and names go through the functions made for them. Many also accept pieces of raw SQL, and those are code.

## What is judgement

An account that can only read, and only the tables it needs, is a good second limit. Alone it is not enough, because reading every client's trades is already serious damage. I would block the change, since the repair takes minutes. If it meant rebuilding a large old tool, I would limit its rights and its users today and plan the repair.

## The case against

The author is right that risk differs: a tool for ten people deserves less effort than a public page. But here the safe way is the cheaper one, so the lower risk is no reason to skip it.

## An example

The same mistake appears when starting programs. A name pasted into a shell command can carry a second command. Hand the arguments over as a list, without a shell. Even then, a name that begins with `-` may be taken as an option by the program that receives it.

## What sounds right and is false

- "Stored procedures are always safe." Not if they build a statement from text inside.
- "We check the input in the browser." Requests can be sent without the browser.
