# Why Search Helps: Results of the Search-as-Reweighting Experiments

@META Alma Nurul Salma · Results note for Prof. Wu · 12 December 2026
@META Status: all six planned experiments run; three are being extended from 500 to 2,000 positions

## Summary

We asked why Monte Carlo tree search (MCTS) improves on the imitation network it is built on. The answer, measured move by move against the Pikafish engine, is that search does not discover moves the network has not considered; it chooses better among the few moves the network already ranks highly. The network's policy proposes a short list and the value head picks from it. Neither part helps on its own: with an uninformative value head search simply returns the network's first choice, and without the policy it plays worse than the network does without any search. The gain is largest in positions where a typical move is expensive, and it stops growing at about 400 simulations.

## 1. Question and measurement

The direction you suggested, modelled on the Tsinghua pass@k study, was to explain why the method works rather than only to report that it does. We therefore measured each move rather than each game. For 2,000 positions, one from each distinct test game, we stored the engine's score for every legal move (Pikafish, depth 12). A move is *approved* if it is within 50 centipawns of the engine's best; the conclusions are the same at 25 and at 100 centipawns. Throughout, the network is the frozen imitation checkpoint and search is MCTS at 400 simulations over it. Nothing was retrained for these experiments.

The hypothesis under test is *search as reweighting*: search re-ranks the network's own candidate moves rather than extending them. Each experiment below was designed so that a specific result would contradict it, and each decision rule was written down before the data were analysed.

## 2. What we found

**Search improves the network, and stays inside its list.** On all 2,000 positions search is approved more often than the network's own first choice (0.755 against 0.683, paired McNemar p < 0.0001), and its move lies in the network's top ten in 95.2% of positions. A negative control showed that the 95% figure needs care: moves by agents that share no weights with the network, including Pikafish itself, already fall in its top ten 72% to 86% of the time, so the meaningful quantity is search's excess over those controls, which is significant against each of them ({{t:main}}). Where the network departs from the human master's move, search recovers 46% of the approval it loses.

@TABLE main | Each experiment, the prediction it tested and the outcome. Positions are 2,000 for the first three rows and a fixed seeded subset of 500 for the rest.
| Experiment | Prediction | Result | Outcome |
|---|---|---|---|
| Pass@k (2,000) | search beats the network's top-1 | 0.755 vs 0.683, p < 0.0001 | held |
| F, negative control (2,000) | top-10 coverage exceeds non-search agents | 95.2% vs 71.6% to 85.8%, each p < 1e-25 | held, effect smaller than it first looked |
| D, where it helps (2,000) | gain grows with the cost of a typical move | +1.8 to +13.2 points across quintiles; +5.9 [+2.1, +9.6] with density held fixed | held |
| B3, degrade the prior (500) | cutting the prior removes the gain | top-5 only: 0.762; top-1 only: 0.680; uniform: 0.498 | held; strict form failed (rare rescues) |
| B1, more simulations (500) | approval saturates | 400 to 800: -0.4 points [-2.6, +1.8] | held for approval; rank kept drifting |
| C, remove the value (500) | without value, no gain | value = 0: 0.662; value = noise: 0.610; full: 0.766 | held |

**The two heads only work together.** {{f:ablation}} sets the ablations side by side. Cutting the policy to its five best moves at every node costs nothing measurable, and cutting it to one removes the whole gain, so search does its work inside a list of about five moves. Replacing the value head with a constant turns search into a copy of the network's first choice (the same move in 96.6% of positions); replacing it with noise makes search leave that choice nearly as often as the real value does (35% of positions against 41%), but for worse moves, and approval falls below the network without search. A uniform policy with the real value head reaches only 0.498.

@FIG col | ablation | research/figures/mechanism/m2_ablation.png | Approval of the move played, 500 positions, Wilson 95% intervals; the dashed line is the network without search. Search gains only when both the policy (which moves to consider) and the value head (which of them is best) are informative; removing either takes it to or below the network's own first choice.

**More search stops helping, but does not stop changing its mind.** {{f:saturation}} shows approval rising from 25 to 400 simulations and flat from 400 to 800, which is what reweighting predicts. The rank of the chosen move does not settle, however: the share of positions in which search plays the network's first choice keeps falling, from 79% at 25 simulations to 53% at 800. Between 400 and 800 simulations the move changes in 78 positions, gaining approval in 15 and losing it in 17. Past 400 simulations the extra search reorders without improving.

@FIG col | saturation | research/figures/mechanism/m1_saturation.png | Left: approval against simulations per move, 500 positions; the band is the network without search. The intervals are for each count alone and look wider than the evidence, because every comparison is paired on the same positions (400 against top-1: p = 2.5e-6). Right: search keeps moving away from the network's first choice after its approval has stopped rising.

## 3. What did not go as predicted

Two parts of the plan failed in their strict form, and we report them as such. First, the brief predicted that search *cannot* recover a good move the policy has cut. It can, rarely: when only the root's list is cut to one move, search finds an approved move outside it in 38 of 164 positions where that was needed, about twice the rate of a random pick. Of those 38 moves, 33 are in the network's own top ten and 17 are its second or third choice, so this is still reweighting within the full network; the strict claim, however, does not hold. Second, the brief predicted that the rank of the chosen move would stop moving with more search; it does not, as {{f:saturation}} shows.

## 4. Limits

All of this is one network, one search configuration (c_puct 1.5) and one domain, run on a single laptop GPU. The three newest experiments used 500 of the 2,000 positions; they are now being extended to all 2,000, and a graded version of the value ablation (the real value plus noise of increasing size) is running, to show how accurate the value head must be for the gain to appear. Each experiment's full record of what was not checked is kept in the project's status file.

## 5. Questions for you

1. Is this the framing you had in mind for the mechanism paper, with the pass@k measurement as the instrument and the ablations as the argument, or would you rather lead with the negative control?
2. Is one network sufficient, or should we repeat the key ablations on a second checkpoint we already have, such as the distilled or the search-trained network? This needs no new training.
3. Should a short version of this result go into the CoG paper, which is at its eight-page limit, or be kept whole for the separate paper?
