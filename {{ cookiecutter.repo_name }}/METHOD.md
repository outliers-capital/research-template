# Method

How we do research here.
- **Process**: An iterative loop: explore, make precise, test, repeat. Shape
it however suits the idea.
- **Rules**: a result that breaks one cannot be cited in the verdict
- **Conventions**: where things go and how they are named.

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
beat, and plots that would show it. Early exploration serves this; until you have
it, you don't yet know what you're testing.

> Good mathematicians prove theorems. Great ones make conjectures. The greatest write
> definitions.

**Final goal: something we can trade with.** A prediction, signal or insight that holds in
unseen data and could improve a trading decision. Judge it on the success metric and
baseline in `IDEA.md`: an alpha on its predictive power, a full strategy on PnL after
costs. A well-supported "no" is also a finished project.

Good practices to guide the process:

- Start exploration with small samples to gain intuition. Plot whenever you can.
- Gather examples of the idea working *and* of it failing.
- Start simple. Add complexity only once the simple version is understood.
- The more attempts, the higher the bar: a good result found after fifty tries can
be the result of chance.
- Negative results are not failures. Understand what went wrong, log it, refine
the idea and go back to explore.
- Don't reinvent the wheel. See if someone has already solved (part of) your problem.
- Keep research inquiries bounded and well scoped. Save interesting ideas for later
sessions (use the log!), don't let them disturb the current project.
- After an idea is discarded or refined, make sure to purge, trim, and
update the shared code. Discarded code stays on the branch it was written.

## Rules

1. **Write before you test.** Before a test result counts, `IDEA.md` states what you
   expect to see, what result would make you drop the idea, and the definitions: target,
   success metric or loss, baseline, and plots. **Stick your neck out**.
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

## Conventions

- **One folder per experiment:** `experiments/NNN-name/`, created with `make experiment`.
- **Label it:** the `run.py` docstring starts with `Explore:` or `Test:` and states the
  question. Parameters go in `config.toml`.
- **Reports are tracked, outputs are not:** `reports/` explains the experiment and its
  results (Markdown, HTML, PDF). Everything else goes to `outputs/`, including the
  `run.json` (commit, config) written by each run; use `git add -f` to track a specific
  result.
- **Experiments never import from each other:** code used by a second experiment moves
  into the package.
