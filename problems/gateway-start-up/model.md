# Model answer

**Limit 5.** The base is built first, so its member `line` prints `+L`. Then come the members of `Gateway`, *in the order in which the class declares them*: `feed`, then `orders`. The constructor lists them the other way round, but that has no effect. Last comes the body of the constructor, `+G`.

At the end of the `try` block everything is destroyed in reverse: the body of `~Gateway`, then `orders`, then `feed`, then the base. The base runs its own destructor body, `-K`, before it destroys its member, `-L`.

**Limit 0.** All parts are built, and `+G` is printed, before the body throws. The constructor has not finished, so there never was a `Gateway`, and `~Gateway` does not run. The members and the base are complete, so they are destroyed in reverse order. All of this happens before the body of the `catch` prints `stop`.

**Limit -1.** `allowed` throws while the value for `orders` is being worked out. At that moment only the base and `feed` exist, so only those two are cleaned up. If the order in the constructor's list counted, `feed` would never have started.

**In production.** Two faults follow from these rules.

- A member that is set from the value of a member declared after it reads something not yet initialised, which is undefined behaviour. Keep the list in the order of the class, so that a reader can see this. `-Wall` warns when the two orders differ (`-Wreorder`), but that warning does not check which member uses which.
- Clean-up placed in a class's own destructor is skipped when a constructor like this one throws. A log-out or a `close` written there never happens, and the exchange may still believe that the session is open.

**The remedy.** Give each resource its own small object, which releases it in its own destructor. Then the language cleans up exactly what was started, however far the constructor came. Check the limit before starting anything, for instance in the function that creates the gateway.
