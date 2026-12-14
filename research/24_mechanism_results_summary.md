# Why Search Helps: Results of the Search-as-Reweighting Experiments

@META Alma Nurul Salma · Results note for Prof. Wu · 14 December 2026
@META Status: all six planned experiments run on all 2,000 positions, plus a graded value-noise test on 500

## Summary

We asked why Monte Carlo tree search (MCTS) improves on the imitation network it is built on. The answer, measured move by move against the Pikafish engine, is that search does not discover moves the network has not considered; it chooses better among the few moves the network already ranks highly. The network's policy proposes a short list and the value head picks from it. Neither part helps on its own: with an uninformative value head search simply returns the network's first choice, and without the policy it plays worse than the network does without any search. The gain is largest in positions where a typical move is expensive. Most of it arrives by 100 simulations, but it does not stop there: on all 2,000 positions approval keeps rising by about one point per doubling of the simulation count, up to 3,200, which contradicts the saturation we had predicted and which a first run on 500 positions had appeared to confirm.

## 1. Question and measurement

The direction you suggested, modelled on the Tsinghua pass@k study, was to explain why the method works rather than only to report that it does. We therefore measured each move rather than each game. For 2,000 positions, one from each distinct test game, we stored the engine's score for every legal move (Pikafish, depth 12). A move is *approved* if it is within 50 centipawns of the engine's best; the conclusions are the same at 25 and at 100 centipawns. Throughout, the network is the frozen imitation checkpoint and search is MCTS at 400 simulations over it. Nothing was retrained for these experiments.

The hypothesis under test is *search as reweighting*: search re-ranks the network's own candidate moves rather than extending them. Each experiment below was designed so that a specific result would contradict it, and each decision rule was written down before the data were analysed.

## 2. What we found

**Search improves the network, and stays inside its list.** On all 2,000 positions search is approved more often than the network's own first choice (0.755 against 0.683, paired McNemar p < 0.0001), and its move lies in the network's top ten in 95.2% of positions. A negative control showed that the 95% figure needs care: moves by agents that share no weights with the network, including Pikafish itself, already fall in its top ten 72% to 86% of the time, so the meaningful quantity is search's excess over those controls, which is significant against each of them ({{t:main}}). Where the network departs from the human master's move, search recovers 46% of the approval it loses.

@TABLE main | Each experiment, the prediction it tested and the outcome, on all 2,000 positions.
| Experiment | Prediction | Result | Outcome |
|---|---|---|---|
| Pass@k (2,000) | search beats the network's top-1 | 0.755 vs 0.683, p < 0.0001 | held |
| F, negative control (2,000) | top-10 coverage exceeds non-search agents | 95.2% vs 71.6% to 85.8%, each p < 1e-25 | held, effect smaller than it first looked |
| D, where it helps (2,000) | gain grows with the cost of a typical move | +1.8 to +13.2 points across quintiles; +5.9 [+2.1, +9.6] with density held fixed | held |
| B3, degrade the prior | cutting the prior removes the gain | top-5 only: 0.756; top-1 only: 0.691; uniform: 0.519 | held; strict form failed (rare rescues) |
| B1, more simulations | approval saturates by 400 | 400 to 800: +1.2 [+0.2, +2.2]; 1,600 to 3,200: +0.9 [+0.1, +1.8] | **failed**; about a point per doubling |
| C, remove the value | without value, no gain | value = 0: 0.684; value = noise: 0.631; full: 0.755 | held |

**The two heads only work together.** {{f:ablation}} sets the ablations side by side. Cutting the policy to its five best moves at every node costs nothing measurable, and cutting it to one removes the whole gain, so search does its work inside a list of about five moves. Replacing the value head with a constant turns search into a copy of the network's first choice (the same move in 96.5% of positions, approved at 0.684 against 0.683); replacing it with noise makes search leave that choice nearly as often as the real value does (36% of positions against 43%), but for worse moves, and approval falls below the network without search (p < 1e-8). A uniform policy with the real value head reaches only 0.519.

@FIG col | ablation | research/figures/mechanism/m2_ablation.png | Approval of the move played, 2,000 positions, Wilson 95% intervals; the dashed line is the network without search. Search gains only when both the policy (which moves to consider) and the value head (which of them is best) are informative; removing either takes it to or below the network's own first choice.

**The value head need not be precise.** To see how accurate the value must be, we added random noise of increasing size to the real value at every leaf, on the 500-position subset ({{f:noise}}). Noise with a standard deviation of 0.2 costs nothing, although it is larger than the typical value gap between the best two of the network's top five candidate moves (median 0.094); search averages it away over its 400 simulations. The gain shrinks at 0.4 and is indistinguishable from no search at 0.8 (p = 0.089 against the network's first choice). This tests independent error only. A weaker network's value head is wrong in the same direction on every visit, which averaging cannot remove, and that remains untested.

@FIG col | noise | research/figures/mechanism/m3_value_noise.png | Approval when the value at each leaf is the real value plus Gaussian noise of the given standard deviation, 500 positions, Wilson 95% intervals. The gain survives noise up to 0.2 and is gone by 0.8.

**More search keeps helping, slowly, and keeps changing its mind.** {{f:saturation}} shows approval rising steeply to 100 simulations and slowly after. We had predicted that it would be flat from 400 to 800, and wrote down beforehand that a gain there with a 95% interval excluding zero would contradict the prediction. On the first 500 positions it was flat (-0.4 points); on all 2,000 it is +1.2 points [+0.2, +2.2] (66 positions gained against 41 lost, p = 0.02), so the prediction fails. A further run to 3,200 simulations, with its own rule fixed in advance, gives 0.767, 0.778 and 0.787 at 800, 1,600 and 3,200: about one point per doubling, and the last step's interval excludes zero only narrowly (+0.9 [+0.1, +1.8], exact p = 0.05). Even at 3,200 simulations only 7% of search's moves lie beyond the network's tenth choice, so the extra gain is still found inside the list. The share of positions in which search plays the network's first choice falls from 78% at 25 simulations to 53% at 800 and 49% at 3,200, where it nearly stops moving.

@FIG col | saturation | research/figures/mechanism/m1_saturation.png | Left: approval against simulations per move, 25 to 3,200, 2,000 positions; the band is the network without search. Counts to 800 come from one run and 1,600 and 3,200 from a second run on the same positions, whose moves at 400 and 800 match the first exactly. The intervals are for each count alone and look wider than the evidence, because every comparison is paired on the same positions (400 against top-1: p = 7e-14). Right: search keeps moving away from the network's first choice, and the drift nearly stops between 1,600 and 3,200 while approval still rises.

## 3. What did not go as predicted

Three parts of the plan failed in their strict form, and we report them as such. First, approval does not saturate at 400 simulations, as described above; the result on 500 positions that seemed to confirm it was a sampling accident in the predicted direction. Second, the brief predicted that search *cannot* recover a good move the policy has cut. It can, rarely: when only the root's list is cut to one move, search finds an approved move outside it in 126 of the 634 positions where that was needed, about twice the rate of a random pick (0.199 against 0.109, exact p < 1e-13), and when every node's list is cut it still does better than a random pick, by less (0.137, p = 0.0075). Of the 126 moves, 95 are in the network's own top ten. Search does not beat the network's own ordering here: in the same 634 positions, simply playing the network's second choice would be approved 36% of the time. Third, the brief predicted that the rank of the chosen move would stop moving with more search; it does not, as {{f:saturation}} shows.

## 4. Limits

All of this is one network, one search configuration (c_puct 1.5) and one domain, run on a single laptop GPU. Every experiment now covers all 2,000 positions except the graded noise test, which used the first 500. Because approval is still rising at 3,200 simulations, the ablations at 400 may not describe longer searches, and counts above 3,200 were not run. Each experiment's full record of what was not checked is kept in the project's status file.

## 5. Questions for you

1. Is this the framing you had in mind for the mechanism paper, with the pass@k measurement as the instrument and the ablations as the argument, or would you rather lead with the negative control?
2. Is one network sufficient, or should we repeat the key ablations on a second checkpoint we already have, such as the distilled or the search-trained network? This needs no new training, and it is also the only way we see to test a value head with systematic rather than random error.
3. Should a short version of this result go into the CoG paper, which is at its eight-page limit, or be kept whole for the separate paper?
