# XiangqiMaster: slide content

13 slides, about 11 minutes: 7 or 8 of talking and 3 for the demo. Each slide has three parts:

- **On the slide**: the only words that go on it.
- **Picture**: what fills the rest.
- **Say**: what I say out loud. Not for the slide.

The thread: a park where people play xiangqi. Every AI is one of the regulars. Slides 3 to 6 are my attempts in the order I made them, and each one ends with the question that led to the next.

Every rating comes from the one league I ran at the end, so the numbers on different slides can be compared.

---

## Slide 1. Title

**On the slide**

> # The Retiree Beat My Neural Networks
> Teaching a laptop to play Chinese chess
>
> Alma Nurul Salma (诺艾玛)

**Picture:** the Retiree's portrait, large, with his cold tea.

**Say**

"This is the Retiree. He has a thermos, he has all day, and he finished above all of my first four attempts at an AI. I trained those for hours. He just counts pieces. Let me tell you how I ended up here."

---

## Slide 2. The question

**On the slide**

> ## One laptop. How strong can it get?
> Copy people → learn alone → think ahead → copy a machine

**Picture:** a path through the park with four empty stools. Each stool fills up on the next four slides.

**Say**

"My project is about xiangqi, Chinese chess. I wanted to know which way of learning gives the strongest player if all you have is one gaming laptop. I had a list of methods to try. I started with the obvious one, and every time something got stuck, it raised the question for the next one."

---

## Slide 3. First try: copy people

**On the slide**

> ## The Copyist
> **How:** show it a position, ask what the human played
> **Lessons:** 141,356 human games
> **Training:** about 8.5 hours
> **Result:** Elo **1831**

**Picture:** the Copyist's portrait. Small corner note: "a random player = 1500".

**Say**

"First I did what most beginners do: copy better players. I collected about 141,000 human games, showed the network a position, and asked it to guess the move the person played. That took 30 rounds of 17 minutes, so about eight and a half hours. It now guesses the exact move about one time in three. Against a player who moves at random, it won 70 games out of 100 and lost one."

"Not bad for day one. But a copy of people only knows what people did. **Could it get better by playing?**"

---

## Slide 4. Second try: learn from winning

**On the slide**

> ## The Dropout and the Loner
> **How:** play yourself. Win +1, lose -1. (PPO)
>
> | | Starts from | Training | Elo |
> |---|---|---|---|
> | The Dropout | the Copyist | 2.5 hours | **1603** |
> | The Loner | nothing | 2.4 hours | **1601** |

**Picture:** the two of them at one table, both looking lost.

**Say**

"So I let them play. The Dropout started from the Copyist's network, the Loner started from zero, and both learned only from winning and losing. I expected the Dropout to be great. It came out more than 200 points *below* the Copyist, and level with the one that started from nothing."

"Later I found out why. Only the part that reads the board had been copied over. The part that chooses moves started fresh, so it had to learn that again. And the Loner? Against the random player: 16 wins, 15 losses, 69 draws. That's a coin toss."

"One 'you won' at the end of a long game doesn't tell you which move was good. **So what if it could get feedback on every move?**"

---

## Slide 5. Third try: think ahead

**On the slide**

> ## The Seer
> **How:** before each move, try out 100 futures. Learn from what they show. (MCTS)
> **Training:** about 25 hours. Twice.
> **Result:** Elo **1826**

**Picture:** the Seer's portrait with a small tree of moves growing out of his fan.

**Say**

"This is the idea behind AlphaZero. Before every move it plays out a hundred possible futures, and the network learns from what the search found. It started as the Copyist, then played 500 games against itself."

"I had to do it twice. The first time, I kept stopping and restarting it, and on every restart it forgot the games it had already played. It got worse as it trained. The second time I saved its memory to disk, and it held together. In my early tests it looked like my best player. In the full league it only tied with the Copyist: 20 wins, 19 losses, 61 draws."

"Twenty-five hours to get back to where I started. **Maybe the problem was the teacher.**"

---

## Slide 6. Fourth try: a better teacher

**On the slide**

> ## The Understudy
> **How:** copy Pikafish, an engine stronger than any human
> **Lessons:** 5,000 engine games, made in about 2 hours
>
> | | Training | Elo |
> |---|---|---|
> | Same size | about 1.5 hours | **1726** |
> | 4 times bigger | about 2 hours, in bursts | **1743** |

**Picture:** the Understudy behind the Old Man, copying his hands.

**Say**

"So I swapped the human teacher for Pikafish. It played 5,000 games against itself, and my network copied those. It came out 100 points below the Copyist. It could only guess the engine's move about 14 times in 100, against about 34 for human moves. An engine's moves turned out to be much harder to copy."

"Maybe the student's brain was too small, then? I made it four times bigger. The laptop overheated, so I trained it in short bursts and let it cool down in between. That gained 17 points, which is inside the margin of error."

"More practice, a better teacher, a bigger brain, and none of them passed the Copyist. **At that point I put everybody in one tournament to see the whole picture.**"

---

## Slide 7. Everybody plays everybody

**On the slide**

> ## Somebody check on the neural networks
>
> | Player | Training | Elo |
> |---|---|---|
> | The Old Man (Pikafish) | not mine | 2498 ± 75 |
> | **The Retiree** | **0 hours** | **1945 ± 21** |
> | The Copyist | 8.5 h | 1831 ± 19 |
> | The Seer | 25 h | 1826 ± 19 |
> | The Understudy, bigger | 2 h | 1743 ± 19 |
> | The Understudy | 1.5 h | 1726 ± 19 |
> | The Dropout | 2.5 h | 1603 ± 21 |
> | The Loner | 2.4 h | 1601 ± 21 |
> | Random | 0 hours | 1500 |

**Picture:** a horizontal bar chart with portraits as labels and the ± as error bars. The training hours sit on the left.

**Say**

"And this is where the Retiree walks in. I wrote him in September, before any of the training, just to have something to compare against: a classic search program, no neural network, no training. He looks three moves ahead, counting both sides, and adds up the pieces. That's his whole personality."

"Zero hours of training, and he's above all four of my attempts. In this table, only the engine beats him."

*Pause. This is the slide people will remember.*

"But look at what he does that the Copyist doesn't. **He looks ahead.** So I went back to the Copyist's kind of network with one question: what happens if I only give it time to think?"

---

## Slide 8. The clue

**On the slide**

> ## Same brain. More time to think.
>
> Good moves, network alone: **68.3%**
> Good moves, same network + search: **75.5%**

**Picture:** two thick bars, nothing else.

**Say**

"I trained the Copyist again on a cleaned-up set of games, froze it so it couldn't learn anything more, and let it look ahead before moving. I tested 2,000 positions from real games and asked Pikafish to mark each move. A move counts as good if it's within half a pawn of the engine's best. Seven more moves in every hundred became good ones, without a minute of extra training. **So what exactly was the thinking doing?**"

---

## Slide 9. Taking it apart

**On the slide**

> ## So I broke it on purpose
>
> | What I took away | Good moves |
> |---|---|
> | Nothing | **75.5%** |
> | Its sense of who is winning | 68.4% |
> | ...replaced by a coin toss | 63.1% |
> | Its shortlist of good moves | 51.9% |
> | *No search at all* | *68.3%* |

**Picture:** the portraits next to the rows: the Scholar, the Dreamer, the Gambler, the Wanderer. Draw the 68.3% as a line across the chart.

**Say**

"Search uses two things from the network: a shortlist of moves worth trying, and a feeling for who's winning. Take away the feeling and the gain is gone. Replace it with random numbers and it plays worse than without search. Take away the shortlist and it falls apart, because it spends its time on silly moves. So the shortlist suggests, the feeling picks, and you need both. **Then I let the broken ones play in the league too, and one of them surprised me.**"

---

## Slide 10. The twist

**On the slide**

> ## Then the Dreamer won more games
> The Dreamer (can't tell who is winning): **1955 ± 27**
> The Scholar (full search): **1887 ± 26**
>
> Had checkmate in one move, and played it:
> Dreamer **17 of 25** · Scholar **11 of 96**

**Picture:** the two portraits facing each other.

**Say**

"I didn't expect this one. The Scholar picks better moves, but the Dreamer has the higher rating. So I replayed games against the random player and watched. The Scholar gets a winning position, feels completely sure of itself, and then often wanders around until the game is a draw. It had checkmate in one move 96 times and played it 11 times. Good moves and good results turned out to be different things, and I only saw it because I measured both."

---

## Slide 11. Demo

**On the slide**

> ## Your turn
> Who wants to play the Retiree?

**Picture:** the opponent screen, live. Keep a one-minute recording ready in case the laptop misbehaves.

**Say**

"All of them are in here, from weakest to strongest. I need one volunteer. You don't have to know the rules, the board shows you where a piece can go."

**What to do**

1. Open `http://127.0.0.1:8502`, pick the Retiree and play three or four moves.
2. Point at the "who is ahead" bar when it moves.
3. No volunteer? Switch to AI against AI: the Scholar against the Dreamer.

---

## Slide 12. The bug that almost fooled me

**On the slide**

> ## 100 games.
> ## Average length: exactly 51.5 moves.
> Something's wrong here.

**Picture:** just the text, with a lot of empty space.

**Say**

"One more story. I had two AIs play 100 games, and the average length came out as exactly 51.5. It looked neat, which was the problem. Neither AI had any randomness, so they had played the same two games 50 times each. My 100 games were really two. Now every game starts with six random moves. If a number looks too tidy, I go and check it."

"Some limits as well. This is all one laptop, so the Loner might do much better with weeks in a data centre. And I still don't know exactly why the Retiree beats the networks."

---

## Slide 13. What I'd like you to remember

**On the slide**

> 1. On a small budget, copying people beat learning alone.
> 2. Thinking ahead helped more than a bigger brain.
> 3. Never underestimate a retiree with a thermos.
>
> ### Thank you. Questions?

**Picture:** all the characters at their tables in the park.

**Say**

"After all those attempts, my advice is short. If you have one laptop, start from human games, then give it time to think. And if an old man in the park offers you a game, maybe say no. Thank you."

---

# Backup slides

Only for questions. Don't present them.

**B1. Full league table.** All 16 players with their intervals, from `results/league_with_bots/elo_random1500.csv`.

**B2. The network.** Board as a 14 × 10 × 9 input, 10 residual blocks, 1,149,349 parameters. Two outputs: move probabilities, and who is winning.

**B3. How a move is marked.** Pikafish at depth 12 scores every legal move. Good means within 50 centipawns of its best. 2,000 positions, each from a different game, 400 simulations per search.

**B4. Where the training hours come from.** Added up from the logs in `results/logs/`. Copyist: 30 epochs at about 17 minutes. Seer: 20 rounds of 25 games, 25.0 hours the first time and 25.3 the second. The hours are for that player's own training only: the Dropout and the Seer also started from the Copyist's 8.5 hours. The league itself ran for almost 46 hours before the five search bots were added.

**B5. The league.** 16 players, everyone plays everyone, 50 or 100 games per pair, six random opening moves. Random is fixed at 1500. A gap of 400 points means an expected score of about 91%.

# Questions I should expect

**Was the bigger Understudy a fair test?**
Not completely. It trained for fewer rounds than the small one because of the heat, although it already guessed the engine's moves slightly better (14.8% against 13.6%). I can say I saw no clear gain, but I can't rule one out.

**Why does a simple program beat a neural network?**
I don't have a proven answer. The Retiree checks every reply three moves deep, so he sees short tactics exactly. The Copyist plays its first instinct and doesn't look ahead. What makes it strange is that Pikafish approves the Retiree's moves less often: 52.8%, against 68.3% for a network trained the same way as the Copyist.

**Isn't the Dreamer the strongest, then?**
Its rating is 1955 ± 27 and the Retiree's is 1945 ± 21. The intervals overlap, so I can't separate them. The Dreamer was also built to be broken, as a test.

**Is 68.3% to 75.5% just luck?**
Very unlikely. Where only one of the two chose a good move, search won 259 times and the network alone 115 times (McNemar's test, p = 7 × 10⁻¹⁴).

**Why is reinforcement learning so weak here?**
It only hears "you won" or "you lost" after a very long game, and it trained for 250,000 steps, about two and a half hours. An earlier version with 500,000 steps against a random opponent (5.8 hours) didn't solve it either. This result is about a small budget. It doesn't say the method is bad.

**Why does the Seer show "~1826" in the demo?**
It thinks for 48 simulations in the demo and had 100 in the league, so the rating is only approximate there.

**What's new in this work?**
Comparing these ways of learning on one machine under one set of rules, and taking the search apart to see which piece does the work.

# If time is short

- **8 minutes:** drop slides 10 and 12, and play only two moves in the demo.
- **5 minutes:** keep 1, 3, 7, 8, 9 and 13, and tell slides 4 to 6 in one sentence each.

# Before presenting

- The Loner and the Dropout have no portraits in the web demo. Use plain silhouettes, or make two in the same style.
- Restart the demo and take a new screenshot of the opponent screen. The saved one shows the old order.
- The slides use the 16-player league. The CoG paper uses the earlier 11-player league, so its numbers differ slightly. Don't mix the two.
