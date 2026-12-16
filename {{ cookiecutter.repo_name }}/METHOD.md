# Method

How we do research here. The goal is **something we can trade with**: a prediction, signal
or insight that holds in unseen data and could improve a trading decision. A well-supported
"no" is also a valuable outcome.

- **Process**: the usual shape of a study, from a question to a decision. Adapt it to the idea.
- **Rules**: what makes a result trustworthy as evidence.
- **Conventions**: where things go and how they are named.

The rules apply once you want a result to count as evidence. Work is organized in **studies**. A study
is one question, with its own `IDEA.md`, `LOG.md` and experiments in `studies/<name>/`.

## Process

```text
   frame ──▶ explore ── write down what you expect ──▶ test ──▶ decide
                ▲                                        │
                └─────── surprise, failure, new question ┘
```

Go around as often as you need. This shape is a default. Use your judgement to skip, reorder
or shrink any part.

**Frame.** Start `IDEA.md`: the question, the trading decision it could inform, and the data
you'll use. It can be rough.
- Set the test data aside before you explore. Split in time order by default.
- Don't reinvent the wheel. See whether someone has already solved (part of) the problem.
- Get data you can trust: check for gaps, duplicates, wrong
  timestamps and outliers.

**Explore.** where the idea and the hypothesis take shape. Aim for a **working**
**definition**: a version of the idea you can measure. Until you have it, you don't yet
know what you're testing.
> Good mathematicians prove theorems. Great ones make conjectures. The greatest write
> definitions.

**Write down what you expect.** Before testing, complete the hypothesis and definitions in
`IDEA.md`: what you expect to see, what result would make you drop the idea, and how you'll
measure it. Stick your neck out.

**Test.** Run it on the test data, and compare against something, whatever makes sense for
the study: a simpler baseline, a placebo (shuffled signal, fake event dates), a control group.

**Decide.** Use it, go around again, or drop it. Judge it on the success metric in `IDEA.md`:
an alpha on its predictive power, a full strategy on PnL after costs. Update "Where it stands"
in `IDEA.md`; dropped directions go in `ARCHIVE.md`.

Good practices to guide the process:
- Keep research sessions bounded. If the scope of the session starts growing, prioritize, and
  defer tasks and ideas to a later session (use the log!).
- Start with small samples and simple models. Add complexity incrementally.
- Plot whenever you can. Collect examples of the idea working *and* failing.
- Think on paper. `LOG.md` is your notebook: your understanding, ideas, and what you'll do
  next. It can be rough. Shape it however suits you better. Feel free to write elsewhere.


  > If you're thinking without writing, you only think you're thinking. (Leslie Lamport)

## Rules

1. **Only tests are evidence.** In a test, what you expect is written in `IDEA.md` before you
   see the result, and the data is unseen.
2. **Test data is unseen only once per study.** Exploration never touches it. After you've
seen a result on it, it is exploration data for that study, and the next test needs unseen
data.
   - Tests written down together can share one look; the report says how many there were.
   - A period is not unseen if the study's idea came from results on it, even in another
   study.
3. **No lookahead.** Use point-in-time data only: nothing a model could not have known
   at that moment.
4. **Report uncertainty.** Every result comes with an estimate of how far off it could be.
   Market data is autocorrelated, so ordinary error bars are too narrow: use a block
   bootstrap or similar.
5. **The repo tells the whole story.** Nothing needed to follow the work lives only in your
   head or in a chat session. Starting from a clean clone, someone new can:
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
