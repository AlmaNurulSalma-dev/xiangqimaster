# 03 — Threats to validity

Organised by the four standard categories. Every threat here is **specific to this study**, and
each is marked for whether it is controlled, mitigated, or simply accepted and reported.

A threat that is accepted and stated costs a paper very little. A threat that is hidden and
then found by a reviewer costs it everything.

---

## 1. Statistical conclusion validity
*Are the inferences from the numbers sound?*

| Threat | Status | Detail |
|---|---|---|
| **Non-independent observations** | **controlled, after a failure** | Deterministic agents replayed one game per colour, so n=100 carried the information of n=2 and intervals were overstated ~7×. Six random opening plies now diversify games; the two games of a colour pair share an opening so the balancing survives. |
| Low power | **accepted, reported** | At 80–100 games per agent, intervals run ±70–100 Elo. Differences smaller than that are **not** claimed. The joint round-robin exists to narrow this. |
| Fishing / multiple comparisons | mitigated | Hypotheses and the lever list were fixed before the runs. No agent was added after seeing results to improve a ranking. |
| Treating overlapping intervals as a difference | **controlled** | The proposal's H1 (MCTS highest) is **not supported**: MCTS 1690.9 ± 92.1 vs IL 1597.1 ± 79.8 overlap. The wording is "no separation", and the repaired head-to-head agrees — MCTS scores 0.50 against IL. |
| Unreliable instrument | mitigated | See [`02-measurement.md`](02-measurement.md) §5. Three instrument defects were found and fixed; the checks that found them are committed as scripts. |

## 2. Internal validity
*Do the differences come from the manipulation?*

| Threat | Status | Detail |
|---|---|---|
| Implementation differences masquerading as algorithm differences | **controlled by design** | One engine, one action space, one encoding, one architecture, one arena. Only `select_move` differs. This is the study's central device and the reason it answers Henderson et al.'s critique rather than repeating it. |
| **Unequal training budget** | **accepted, reported** | Matched in self-play steps for the RL conditions; imitation consumes a fixed corpus; minimax trains not at all. Results are "at this budget", never "at equal compute". |
| Infrastructure artefacts attributed to algorithms | **controlled, after a failure** | Discarding the MCTS replay buffer on resume cost 1703 → 1582 Elo. Persisting it recovered 1691. The regression was infrastructure, not method — and would have been silently credited to the algorithm. It is reported as a finding. |
| Confounded comparison in the planned analysis | **identified, design changed** | `mcts_v2` is warm-started from the imitation checkpoint **and then trained further**; the two checkpoints' first convolution differs. "The same network with and without search" is false of it, so the pass@k design uses MCTS over the *frozen* imitation checkpoint and keeps the trained agent as a separate arm. |
| Colour advantage | **controlled** | Alternated within every pairing. |
| Selection effects in the corpus | mitigated | Split at whole-game level with a fixed seed; no position from a training game can reach validation or test. |

## 3. Construct validity
*Do the measures capture the ideas?*

| Threat | Status | Detail |
|---|---|---|
| Elo cannot represent non-transitivity | **accepted, mitigated** | A cycle collapses into three similar ratings. The full head-to-head matrix is always reported beside the fit. |
| Draw-heavy play compresses the signal | **accepted, reported** | Under the 300-ply cap many pairings draw often (65.5% in the current run). A draw is informative about *similarity*, not about strength, so pairings that draw heavily carry little discriminating information whatever n is. |
| Move-prediction accuracy ≠ move quality | **accepted, labelled** | It measures agreement with a demonstrator, which is what imitation optimises. It is never described as quality. |
| "Paradigm" is a researcher-defined category | **accepted, argued** | The levels are one per source of learning signal, and the four principal methods are shown to span the two axes that matter (whether the agent searches; where its knowledge comes from), so a fifth adds no new category. |
| The engine anchor's assigned rating | **open** | The absolute scale rests on one number whose provenance (depth, hardware, time control) must be stated. Currently a placeholder. |

## 4. External validity
*How far do the conclusions travel?*

| Threat | Status | Detail |
|---|---|---|
| **Single scale** | **accepted, central** | Every result comes from one consumer laptop GPU, ~100 GPU-hours total. The landmark systems used three to four orders of magnitude more. Conclusions are explicitly indexed to this scale; the scale is reported as a parameter of the study, not apologised for. |
| One game | accepted | Findings are about Xiangqi. The apparatus generalises; the numbers do not. |
| One checkpoint per condition | **accepted, reported** | No seed replication per paradigm. Variance *between training runs* is unmeasured — a real limitation, and the one most directly in tension with the Henderson et al. argument the study invokes. |
| Corpus population | accepted, scoped | Recorded competitive human play, not casual or online. Conclusions about "human-like" play are scoped to that population. |
| Engine as ceiling | accepted | A single engine at a single depth; not "all engines". |

## 5. The threats that would most change the conclusions

If a reviewer had time for only three objections, these are the ones that bite:

1. **No seed replication.** A paper citing Henderson et al. on run-to-run variance, which then
   reports one run per condition, is open to its own critique. Honest wording and, if the
   budget allows, two seeds for the headline conditions.
2. **Unequal budget across paradigms.** "MCTS is strongest" may partly mean "MCTS was given
   search at inference time that the others were not". The planned pass@k analysis attacks
   exactly this by holding the network fixed.
3. **Power.** With intervals of ±70–100 Elo, most of the interesting differences are
   indistinguishable. The honest finding — *no separation between paradigms, all far below the
   engine* — is a real result, but it must be stated as the finding rather than dressed as a
   ranking.

## 6. Documented, not hidden

Known defects in existing results are recorded rather than quietly fixed:
`../results/STALE-HEAD-TO-HEAD.md` (how the corrupted matrices were recovered and verified),
`../research/21_cog_paper_CUT-LOG.md` (every cut made to reach the page limit and why), and
`../agents.md` (the bug pattern, so the next person recognises it).
