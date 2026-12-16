# Method

How we do research here.
- **Process**: An iterative loop: explore, make precise, test, repeat. Shape
it however suits the idea.
- **Rules**:  what makes a result trustworthy as evidence.
- **Conventions**: where things go and how they are named.

Work is organized in **studies**. A study is one question, with its own `IDEA.md`, `LOG.md`
and experiments in `studies/<name>/`. Below, `IDEA.md` and `LOG.md` mean those of the study.

## Process

```text
   explore  ──── write down what you expect ────▶  test  ──▶  result
      ▲                                              │
      └───────── surprise, failure, new question ────┘
```

Go around as often as you need. Exploring is where the idea and the hypothesis take
shape, and anything goes there.

**First goal: a working definition.** Before anything else, aim for a measurable version
of the idea: what you'd measure, what counts as success (or the loss), what you'd compare
it against, and plots that would show it. Early exploration serves this; until you have
it, you don't yet know what you're testing.

> Good mathematicians prove theorems. Great ones make conjectures. The greatest write
> definitions.

**Final goal: something we can trade with.** A prediction, signal or insight that holds in
unseen data and could improve a trading decision. Judge it on the success metric in
`IDEA.md`: an alpha on its predictive power, a full strategy on PnL after costs. A
well-supported "no" is also a valuable outcome.

Good practices:

**Exploration**
- Don't reinvent the wheel. See whether someone has already solved (part of) the problem.
- Start with small samples and simple models. Add complexity incrementally.
- Plot whenever you can. Collect examples of the idea working *and* failing.

**Testing**
- Compare against something, whatever makes sense for the study: a simpler baseline, a
  placebo (shuffled signal, fake event dates), a control group.
- Split in time order by default. If another split suits the study better (held-out
  instruments, purged cross-validation), say why it doesn't leak.
- Market data is autocorrelated, so ordinary error bars are too narrow. Use a block
  bootstrap or similar.

**Working**
- Keep research sessions bounded. If the scope of the session starts growing:
prioritize, and defer tasks/ideas to later session (use the log!).
- Think on paper. `LOG.md` is your notebook: your understanding, ideas, and what you'll do
  next. It can be rough. Shape it however suits you better. Feel free to write elsewhere.

  > If you're thinking without writing, you only think you're thinking. (Leslie Lamport)

## Rules

1. **Exploration never touches test data, and never concludes.** Decide the splits in
   `IDEA.md` before exploring. Only `Test:` experiments count as evidence.
2. **Write before you test.** Before a test result counts, `IDEA.md` states what you
   expect to see, what result would make you drop the idea, and the definitions: target,
   success metric or loss, comparison (if any), and plots. Stick your neck out.
3. **No lookahead.** Use point-in-time data only: nothing a model could not have known
   at that moment.
4. **Test data counts as test data only once per study.** After you've seen a result on it,
   it is exploration data for that study, and the next test needs unseen data. Tests
   written down together can share one look; the report says how many there were. A period
   is not unseen if the study's idea came from results on it, exploratory or not, even in
   another study. If another study already used the period, to explore or to test,
   `IDEA.md` and the report say so.
5. **Report uncertainty.** Every result comes with an estimate of how far off it could be.
6. **The repo tells the whole story.** Nothing needed to follow the work lives only in your head or in a chat session. Starting from a clean clone, someone new can:
   - **understand it** from `IDEA.md`, `GLOSSARY.md` and the reports;
   - **reproduce** every dataset, figure and table behind the reports, with
     `make requirements` and `make run STUDY=name E=NNN`.

## Conventions

- **One folder per study:** `studies/<study>/`, created with `make study`. The index in
  `README.md` is current: each study has a row with its question, status, and exploration
  and test periods.
- **One folder per experiment:** `studies/<study>/experiments/NNN-name/`, created with
  `make experiment`. Numbers restart in each study, so shared documents write
  `<study>/NNN`.
- **Label it:** the `run.py` docstring starts with `Explore:` or `Test:` and states the
  question. Parameters go in `config.toml`.
- **Reports are tracked, outputs are not:** `reports/` explains the experiment and its
  results (Markdown, HTML, PDF). Everything else goes to `outputs/`; use `git add -f` to
  track a specific result. The exception is `outputs/run.json`, which is tracked: each run
  records there its config and the commits of this repo and `quant`.
- **`LOG.md` is written by humans only.** AI agents read it but never edit it.
- **Experiments and studies never import from each other:** code used by a second
  experiment moves into the package. If only one study uses it, it goes in a module named
  after the study (`max-exposure` → `max_exposure.py`); otherwise, in a general one.
- **Datasets used by one study are saved under its name:**
  `save_intermediate(df, "max-exposure/panel")`.
