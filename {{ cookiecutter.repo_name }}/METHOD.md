# Method

How we do research here, in two parts. The **rules** are binding: a result that breaks
one cannot be cited in the verdict. The **process** is free: shape it however suits the
idea, within the rules.

## Rules

1. **Write before you test.** Before a test result counts, `IDEA.md` states what you
   expect to see, what result would make you drop the idea, and the definitions: target,
   success metric or loss, baseline, and plots. Stick your neck out.
2. **Exploration never touches test data, and never concludes.** Decide the splits in
   `IDEA.md` before exploring. The verdict cites only `Test:` experiments.
3. **No lookahead.** Use point-in-time data only: nothing a model could not have known
   at that moment. Split in time order, never at random.
4. **Count every attempt.** Each parameter set, model or look at the test data is an
   attempt. Record the count in `LOG.md`.
5. **Beat a simpler baseline, with uncertainty.** Every result is compared against the
   baseline in `IDEA.md` and reported with its uncertainty.
6. **Write it yourself.** `LOG.md` is written by humans only. Use AI for the research as
   much as you like, but the decisions and the record are yours. You own a result once
   you can explain it, and anyone on the team should be able to understand it from what
   you wrote. Dead ends are written up too, in `ARCHIVE.md`.

   > If you're thinking without writing, you only think you're thinking. (Leslie Lamport)

7. **Anyone can reproduce every result.** Someone new to the repo can regenerate every
   dataset, figure and table in the results from a clean clone: `make requirements`,
   then `make run E=NNN`.

## Process

```text
   explore  ──── write down what you expect ────▶  test  ──▶  verdict
      ▲                                              │
      └───────── surprise, failure, new question ────┘
```

Go around as often as you need. Exploring is where the idea and the hypothesis take
shape, and anything goes there.

**First goal: a working definition.** Before anything else, aim for a measurable version
of the idea: what you'd measure, what counts as success (or the loss), the baseline to
beat, and the plots that would show it. Early exploration serves this; until you have
it, you don't yet know what you're testing.

> Good mathematicians prove theorems. Great ones make conjectures. The greatest write
> definitions.

What tends to help:

- Work on small, random samples. Plot whenever you can.
- Gather examples of the idea working *and* of it failing.
- Start simple. Add complexity only once the simple version is understood.
- The more attempts, the higher the bar: a result found after fifty tries needs to be
  much stronger than one found on the first.
- For time series, estimate uncertainty with a block bootstrap, not an ordinary one.
- A surprise in a test is not a failure: go back to exploring, and say so in `LOG.md`.

## Other good rules of thumb

- Don't reinvent the wheel. See if someone has already solved (part of) your
problem.
- Keep research inquiries bounded and well scoped. Save interesting ideas for later sessions, don't let them disturb the current project.
- After an idea is discarded or refined, make sure to purge, trim, and
update the shared code. Discarded code stays on the branch it was written.
