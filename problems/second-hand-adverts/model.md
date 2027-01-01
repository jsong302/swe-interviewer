## The bug

The cursor holds the price and the **id** of the last advert shown. The search for the next page starts at the first advert with that price and goes on until it finds the id. If that advert has been removed, the search runs past **all** adverts with the same price, and this reader never sees the ones that were still to come. If its id was used again at the same price, the search stops after the new advert and skips that too.

The last advert of a page has to be removed before the reader goes on, and another with its price must still come. That is rare, and a second try from the first page works.

## The fix

The list is ordered by price, then by the number in which adverts were added. The cursor should hold exactly these two. The next page then starts at the first advert that is greater than this pair, whether the last one still exists or not. A binary search finds it in O(log n), and the walk through equal prices is gone.

An id says **which** advert it was. A price and a number say **where** it was, and that outlives the advert.

## Traps

- Going back to the first advert of the price when the id is not found. Now adverts are shown twice.
- Remembering removed adverts by id. An id can be used again, and then the cursor points at the new advert in a different place.
- Counting how many adverts the reader has seen. Every removal before that place skips one, and every addition repeats one.
- Price alone in the cursor. A page that ends in the middle of equal prices loses or repeats some.

In a database, ask for the rows after this pair in the same order, with an index on both columns. Unlike a large `offset`, that costs about the same on page 1 and page 1,000. A strong candidate also treats the cursor as input from outside, and checks it.

## The change

- **Every second batch is left out.** The same subject from the other side: the position counts rows, and the job itself removes them. After deleting 5,000 messages, the next 5,000 are at the front, and the job skips them. Skip only the messages that were kept.
- **Message first, picture second.** If the second step fails, the name of the picture is lost. Delete the picture first. If the job then stops, the message is still there, and the next run finishes the work.
- **One damaged file ends the run.** Catch the error for each message, keep that message, and go on.
- **5,000 rows lock the table for 5 seconds.** At most 1 is allowed. Use 500, with short waits.

A strong reviewer tries six messages with a batch of two on paper, and two are left. They ask for an alert when old messages remain after a run.
