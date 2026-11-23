# Research methodology

Methodology documents for the research-methods course, separated from the engineering
specifications so they can be read — or submitted — on their own.

| | |
|---|---|
| [`01-research-design.md`](01-research-design.md) | design type, unit of analysis, variables, operationalisation, sampling, randomisation, what the design can and cannot support |
| [`02-measurement.md`](02-measurement.md) | the Elo instrument and its three assumptions, accuracy, the planned pass@k instrument, instrument integrity |
| [`03-validity.md`](03-validity.md) | threats across the four standard categories, each marked controlled / mitigated / accepted |
| [`04-data-management.md`](04-data-management.md) | provenance, processing, integrity, retention, licensing, the environment results are indexed to |
| [`05-ethics.md`](05-ethics.md) | human subjects, honest reporting, anonymous review, AI-assistance disclosure, dual use |

## Where everything else lives

| | |
|---|---|
| [`../project.md`](../project.md) | what the project is and why |
| [`../status.md`](../status.md) | where it stands, the research pitch, open decisions |
| [`../agents.md`](../agents.md) | how to work in the repository |
| [`../research/03_research_framework.md`](../research/03_research_framework.md) | research questions, objectives, hypotheses |
| [`../research/02_literature_review.md`](../research/02_literature_review.md) | thematic survey and the research gap |
| [`../docs/`](../docs/) | engineering specifications: engine, data pipeline, network, training, evaluation |
| [`../research/papers/`](../research/papers/) | breakdowns of the two papers this work is modelled on |

## How to read these

The design documents are deliberately **specific rather than generic**. A methods document that
could describe any study describes none; everything here names the actual variable, the actual
number, the actual failure.

That last part is intentional. This project found three real defects in its own instruments —
a score matrix that mixed two statistics, deterministic agents whose hundred games were two
games repeated, and a validity check that passed on a file whose cross-references had all
vanished. Each had already produced numbers that looked publishable. They are written up rather
than quietly fixed, in [`02-measurement.md`](02-measurement.md) §5 and
[`03-validity.md`](03-validity.md), because how a study catches its own errors is itself a
methodological result — and the three share a pattern worth learning:

> **Each was caught by checking a number against a second source that had to agree with it.**

## The thread running through all five

The study's methodological argument cites Henderson et al. on reinforcement-learning results
that look stronger than their evidence supports. That makes honesty load-bearing rather than
decorative: a number overstated here would undermine the paper's own premise.

So the recurring moves are: state the scale a conclusion is indexed to; report the hypothesis
that failed as failed; prefer "no separation" to a ranking the intervals do not support; and
record the defects along with the fixes.
