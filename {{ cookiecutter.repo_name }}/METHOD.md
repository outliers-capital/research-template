# Method

How we do research here. Work is organized in **studies**. A study is one research question,
with its own `IDEA.md`, `LOG.md` and experiments in `studies/<name>/`.

- **Process**: the usual shape of a study, from a question to a decision. Adapt it to the idea you are working on.
- **Rules**: what makes a result trustworthy as evidence. They apply once you want a result to count as evidence.
- **Conventions**: where things go and how they are named.

## Process

A study aims for **something we can trade with**: a prediction, signal or insight that holds
in unseen data and could improve a trading decision. A well-supported "no" is also a valuable
outcome.

    frame ──▶ explore ── write down what you expect ──▶ test ──▶ decide
                 ▲                                        │
                 └──── surprise, failure, new question ───┘

This shape is a default. Use your judgement to skip, reorder or shrink any part. Iterate within
exploration as much as you like. Each trip through `test` uses up test data, so go there when
you have something worth testing.

**Frame.** Start `IDEA.md`: the question, the trading decision it could inform, and the data
you'll use. It can be rough.
- Set the test data aside before you explore. Split in time order by default. If you have
  enough history, keep a second test period in reserve.
- Don't reinvent the wheel. See whether someone has already solved (part of) the problem.
- Check your data for gaps, duplicates, wrong timestamps and outliers.

**Explore.** Where the idea and the hypothesis take shape. Aim for a **working
definition**: a version of the idea you can measure.

> Good ~~mathematicians~~ quants prove theorems. Great ones make conjectures. The greatest write
> definitions.

**Write down what you expect.** Before testing, complete the hypothesis and definitions in
`IDEA.md`: what you expect to see, the success metric and how you'll measure it, and what
result would make you drop the idea. When possible, set the minimum improvement in the success
metric worth pursuing. Stick your neck out.

**Test.** Run it on the test data, and compare against something, whatever makes sense for
the study: a simpler baseline, a placebo (shuffled signal, fake event dates), a control group.
Report all hypotheses tested together, not just the winner. Then mark the period as used in
`IDEA.md`.

**Decide.** Use it, go around again, or drop it. Judge it on the success metric in `IDEA.md`:
an alpha on its predictive power, a full strategy on PnL after costs. Update "Where it stands"
in `IDEA.md`; dropped directions go in `ARCHIVE.md`.

Good practices to guide the process:

- **Keep sessions bounded.** When new questions and ideas keep coming up, write them in `LOG.md`
  and come back to them in a later session.
- **Start small and simple.** Use small samples and simple models, and add complexity one
  step at a time.
- **Build intuition.** Plot the data, and collect examples of the idea working *and*
  failing.
- **Account for dependence.** Market observations are rarely independent: serial correlation,
  overlapping horizons, shared market conditions, all affect effective sample size. Choose
  statistical procedures accordingly.
- **Think on paper.** `LOG.md` is your notebook: what you understand, your ideas, and what
  you'll do next. It can be rough. `IDEA.md`, `GLOSSARY.md` and the reports should let
  someone new follow the study.

  > If you're thinking without writing, you only think you're thinking. (Leslie Lamport)

## Rules

1. **Only tests are evidence.** A test checks, on unseen data, a hypothesis written down in
   `IDEA.md` before the run. Exploratory results inform hypotheses but do not count as
   confirmatory evidence.

2. **Test data is unseen only once per study.** Exploration never touches it. After you've
seen a result on it, it is exploration data for that study, and the next test needs unseen
data.
   - Tests written down together can share one look; the report says how many there were.
   - A period is not unseen if the study's idea came from results on it, even in another
     study.

3. **No lookahead.** Use point-in-time data only. Every feature, transformation, universe
   definition and external data source must reflect what was available at prediction time.
   Pay particular attention to revised data, overlapping labels and survivorship bias.

4. **Every conclusion states its uncertainty:** an error bar, the spread across periods or
   instruments, or a comparison with a placebo.

5. **Every conclusion can be traced and rerun.** `IDEA.md` and the reports say what was
   decided and why, and the results it rests on rerun with `make requirements` and
   `make run STUDY=name E=NNN`.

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
  records there its config and the commits of this repo and `quant`. `run.py` ends with
  `finish_run(paths)`, which fills in `finished_at`. While it is null, the run is in progress,
  crashed or was interrupted, and its reports may be incomplete or from an earlier run.
- **`LOG.md` is written by humans only.** AI agents read it but never edit it.
- **Experiments and studies never import from each other:** code used by a second
  experiment moves into the package. If only one study uses it, it goes in a module named
  after the study (`max-exposure` → `max_exposure.py`); otherwise, in a general one.
- **Datasets used by one study are saved under its name:**
  `save_intermediate(df, "max-exposure/panel")`.
