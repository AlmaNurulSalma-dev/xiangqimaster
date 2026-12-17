# Meeting with Prof. Wu: what to say

**16 December 2026 · about 15 minutes**

**Bring:** the laptop with the demo running, the 4-page results note
(`research/24_mechanism_results_summary.pdf`) and the Elo chart (Fig. 1 of the handbook PDF).

**Remember one thing:** say "search made the moves better". Do not say "MCTS is the best player":
in the league it is level with the human-copying network.

---

## 1. Start (30 seconds)

- "I taught a computer to play Xiangqi in five different ways."
- "Only one thing made it play better: looking ahead before each move. This is called search."
- "Then I followed your suggestion and checked *why* search helps."

---

## 2. The five ways I taught it (3 minutes)

"All my players use the **same network**. It looks at the board and says two things: which moves
look good, and who is winning. I only change **how it learns**."

1. **Copy human masters** (imitation learning)
   - "I showed it 110,000 games by professional players."
   - "It learns to guess the master's next move."
   - "It guesses right about 1 time in 3."

2. **Learn from winning and losing** (PPO = Proximal Policy Optimisation)
   - "Nobody shows it good moves."
   - "It plays, gets +1 for a win and -1 for a loss, and slowly prefers moves that win."
   - "'Proximal' means it only changes a little each time, so it stays stable."

3. **Copy masters first, then PPO**
   - "Learn from a teacher first, then from practice."
   - "But the library reset the part that chooses moves, so most of the human learning was lost."

4. **Look ahead** (MCTS = Monte Carlo Tree Search, the AlphaGo method)
   - "Before each move, it imagines a few hundred possible futures."
   - "The network says which moves to imagine, and who is winning at the end."
   - "Then it plays the move it explored most."

5. **Copy a stronger engine** (distillation)
   - "Pikafish is a free Xiangqi engine, much stronger than any human."
   - "I trained the network to copy Pikafish's moves instead of humans'."
   - "I tried a normal network and one 4 times bigger."

**Plus two players that learn nothing:**
- **Random:** picks any legal move. It is the bottom of the scale, fixed at 1500.
- **Minimax:** a classic calculator. It checks every move and reply, 1, 2 or 3 moves deep, and
  counts the pieces. I wrote it myself.

---

## 3. How I found out search is what helps (3 minutes)

**Show the Elo chart.** "Higher is stronger."

- **First:** "Copying masters beat learning from wins and losses."
- **Second:** "I tried to make the network itself better, three ways. None worked."
  - Train longer: it stopped improving.
  - A stronger teacher (Pikafish): no better than copying humans.
  - A 4 times bigger network: almost no change.
- **Third:** "I ran one big league. Every player against every other, 5,500 games."
  - "The best player below Pikafish is the calculator at 3 moves deep."
  - "The calculator gets much stronger with every extra move it looks ahead."
- **So:** "Making the network better did nothing. Looking further ahead helped."

**Say this before he asks:**
- "In the league, the search player and the human-copying player are level."
- "But that is not a fair test: the search player's network had been trained more, so it is a
  different network."
- "So I did a fair test."

---

## 4. The fair test (1 minute)

- "Same network. Once without search, once with search. Nothing else changes."
- "Pikafish judged every move, in 2,000 new positions."
- "Without search: 68% good moves. With search: 76%."
- "**Same network, plus search, better moves.**"
- "This is like the Tsinghua paper you sent: does it find new answers, or choose better among old
  ones?"

---

## 5. Why search helps (3 minutes)

**The answer in one line:** "Search does not find new moves. It picks better from the network's
own short list."

Five things I checked:

1. **Where does search's move come from?**
   "Almost always from the network's own top 10. Never from outside its top 50."
2. **Does it need the network's list?**
   "Yes. Without the list, search plays *worse* than no search."
3. **Does it need the network's judgement of who is winning?**
   "Yes. Without it, search just repeats the network's first choice."
4. **Where does it help most?**
   "In hard positions, where one mistake is expensive."
5. **Does more thinking time stop helping?**
   "I expected it to stop. **I was wrong.** It keeps improving, slowly."

**Short summary:** "The network makes a short list, and its judgement picks from the list. Search is
what lets it pick."

**Say the limits yourself:**
- "Tsinghua's main graph cannot be made in Xiangqi, because a position only has about 40 moves."
- "So far I tested only one network."

---

## 6. Show the demo (3 minutes)

"I built a website for the defence. You can play my bots or watch them play each other."

**Show, in this order:**
1. **Choose an opponent:** 8 characters, each one is one of my players.
2. **Play a few moves:** the bar beside the board shows who is winning.
3. **AI vs AI:** every move gets a grade, from "brilliant" to "blunder".
4. **Game over:** the result and a review of the whole game.
5. **Compare:** one position, several bots, each with its own answer.

**The 8 bots:**

| Character | What it is |
|---|---|
| The Nephew | Random |
| The Courier | Calculator, 1 move deep |
| The Shopkeeper | Calculator, 2 moves deep |
| The Retiree | Calculator, 3 moves deep |
| The Copyist | Copies human masters |
| The Understudy | Copies Pikafish |
| The Seer | Looks ahead (MCTS) |
| The Old Man | Pikafish itself |

- **If he asks where PPO is:** "It was the weakest, almost as weak as random, so I left it out of
  the demo."
- **If he asks about the ratings on the cards:** "They are old numbers. I will update them."

---

## 7. Close (1 minute)

- "What do you think of this?"
- "Do you have any suggestions?"
- "Is there anything I should fix or improve?"

**Then listen and take notes.**

---

## If he asks

| Question | Short answer |
|---|---|
| Why trust Pikafish as the judge? | "It beats every one of my players almost every game." |
| What is a 'good move'? | "At most half a soldier worse than Pikafish's best move." |
| Is it significant? | "Yes, very: p below 0.0001." |
| What is new? | "Not *that* search helps, but *where its move comes from*." |
| Why is the calculator so strong? | "I don't know yet. It is an open question." |
| What computer? | "One laptop, RTX 4060, 8 GB." |

## Don't bring up unless asked

- Old bugs and old rating tables.
- PPO details and data processing.
