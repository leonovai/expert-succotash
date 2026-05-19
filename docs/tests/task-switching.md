# Task Switching (Number-Letter Task)

## What it measures

**Cognitive flexibility** — the ability to rapidly shift between different task rules or mental sets. When participants must switch from one task to another, they are slower and less accurate than when repeating the same task. This "switch cost" reflects the time and effort required to reconfigure the cognitive system: disengaging the previous task set, loading the new one, and resolving any lingering interference from the prior task (called "task-set inertia").

## Original papers

- Rogers, R.D., & Monsell, S. (1995). Costs of a predictable switch between simple cognitive tasks. *Journal of Experimental Psychology: General*, 124(2), 207–231. (foundational number-letter task design)
- Monsell, S. (2003). Task switching. *Trends in Cognitive Sciences*, 7(3), 134–140. https://doi.org/10.1016/S1364-6613(03)00028-7

## Standard procedure

**Rogers & Monsell (1995) number-letter task:**
- Stimuli: digit-letter pairs (e.g. "3B", "A7") shown in one of four quadrants of a screen.
- Quadrant determines task: top two → letter task; bottom two → digit task (or explicit cue word before each stimulus).
- Letter task: is the letter a vowel or consonant? (left or right button)
- Digit task: is the digit odd or even? (left or right button)
- Trials cycle: AABBAABB... (every 2 trials task switches).
- Preparation interval (RSI) varies: 150–1200 ms. Longer RSI reduces switch cost.
- Trials: 200–400.

**Planned implementation (simplified):**
- One stimulus at a time with an explicit color cue indicating which rule to apply.
- Rule 1 (blue cue): is the digit odd or even?
- Rule 2 (orange cue): is the digit greater or less than 5?
- Alternating rule switches, predictable sequence.
- ~80 trials (~40 per rule, ~40 switch trials).
- Duration: ~4–5 minutes.

## Scoring

- **Switch cost (RT)**: mean RT on switch trials − mean RT on repeat trials. Primary measure. Lower is better.
- **Switch cost (accuracy)**: error rate on switch − error rate on repeat.
- **Residual switch cost**: even with maximum preparation time (~1200 ms), a ~30–50 ms cost remains — reflects endogenous reconfiguration limits.

| Switch cost (ms) | Flexibility level |
|---|---|
| < 50 | Excellent |
| 50–100 | Good |
| 100–200 | Average |
| > 200 | Below average |

Note: baseline switch costs vary enormously with task design. The number above is approximate for a simple two-task design with medium preparation (~300 ms RSI).

## What the score reflects

- High switch cost → difficulty disengaging from previous task set and re-engaging the new one.
- Sensitive to frontal lobe function, aging (older adults show disproportionately large costs), ADHD, and schizophrenia.
- Unlike most EF tests, switch cost does not strongly correlate with other executive function measures (a "unity and diversity" finding — EF is not a single factor).

## Known confounds

- Preparation time (RSI): the most important parameter. Switch costs with 150 ms RSI are ~200 ms; with 1200 ms RSI, ~50 ms. Must be fixed across sessions.
- Task difficulty: if one task is harder than the other, asymmetric switch costs appear (harder task shows larger cost in one direction).
- Practice: large improvement over the first 50–100 trials. Need several practice blocks before measuring.
- Task-set inertia: the longer you've been doing one task, the harder it is to switch away. Trial history confounds individual trial RT.
