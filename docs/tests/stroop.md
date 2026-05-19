# Stroop Color-Word Task

## What it measures

**Inhibitory control** — the ability to suppress an automatic, prepotent response (reading the word) in order to execute a deliberate, goal-directed one (naming the ink color). Reading is so overlearned in literate adults that it happens automatically and interferes with intentional color naming. The Stroop effect (slowing on incongruent trials) is one of the most replicated findings in cognitive psychology.

The task taps the anterior cingulate cortex and dorsolateral prefrontal cortex — the executive control network responsible for conflict detection and resolution.

## Original papers

- Stroop, J.R. (1935). Studies of interference in serial verbal reactions. *Journal of Experimental Psychology*, 18(6), 643–662. https://doi.org/10.1037/h0054651
- MacLeod, C.M. (1991). Half a century of research on the Stroop effect: an integrative review. *Psychological Bulletin*, 109(2), 163–203. https://doi.org/10.1037/0033-2909.109.2.163

## Standard procedure

**Classic paper-and-pencil version (Stroop 1935):**
- Three pages: (W) color words in black ink — read aloud; (C) colored patches — name color; (CW) color words in incongruent ink — name ink color.
- 100 items per page, 45 seconds each.
- Score: items completed per condition and an interference score (Golden's formula or simple CW − C difference).

**Computerized version (current implementation):**
- Single trials: one word at a time in colored ink.
- Four colors: RED, GREEN, BLUE, YELLOW.
- 48 trials: 12 congruent (word = ink, 1 per color × 3 repeats), 36 incongruent (word ≠ ink, 3 per incongruent combination).
- Response: tap the button matching the ink color.
- Trial structure: 250 ms blank gap → stimulus (3 s window, response ends trial).
- Score: **interference effect in ms** = mean incongruent RT − mean congruent RT. Lower = better inhibition.

## Scoring

| Interference (ms) | Level |
|---|---|
| < 50 | Excellent inhibitory control |
| 50–100 | Good |
| 100–150 | Average |
| > 150 | Below average |
| > 200 | Poor (or fatigue/inattention) |

Note: norms vary significantly with implementation. These are approximate for computerized button-press versions. Paper-based norms (items per 45 sec) are not comparable.

Accuracy is a secondary measure — ceiling effects are common in healthy adults (>90%).

## What the score reflects

- Low interference → strong executive control, efficient suppression of automatic responses.
- Sensitive to ADHD, frontal lobe damage, aging (interference increases with age), fatigue.
- Widely used as part of executive function batteries.

## Known confounds

- Reading fluency: poor readers show smaller interference effects (less automatic word reading = less conflict).
- Color vision deficiency: directly invalidates the task.
- Processing speed: global slowing from any cause inflates both conditions equally — the *difference* (interference score) is more robust than raw CW RT alone.
- Contingency learning: if certain color-word pairings repeat consistently, participants learn to anticipate — a confound that this implementation does not fully control for.
- Language: task assumes fluent literacy in the language of the color words.
