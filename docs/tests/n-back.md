# N-Back Task (2-Back)

## What it measures

Working memory **updating** — the continuous process of monitoring a stream of stimuli, comparing each to what was seen N steps ago, and replacing outdated items in memory with new ones. Distinct from pure storage (digit span): the cognitive demand here is the constant refresh cycle, not just holding a fixed set of items.

**Important caveat**: Kane & Conway (2007) showed that N-back correlates only weakly with traditional working memory span tasks (like digit span or reading span). It may be measuring attention control and processing speed as much as working memory capacity per se. This is contested but worth knowing.

## Original papers

- Kane, M.J., Conway, A.R.A., Miura, T.K., & Colflesh, G.J.H. (2007). Working memory, attention control, and the N-back task: a question of construct validity. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 33(3), 615–622. https://doi.org/10.1037/0278-7393.33.3.615
- Jaeggi, S.M., Buschkuehl, M., Jonides, J., & Perrig, W.J. (2008). Improving fluid intelligence with training on working memory. *PNAS*, 105(19), 6829–6833. https://doi.org/10.1073/pnas.0801268105

## Standard procedure

- Letters (typically consonants, no vowels to avoid visual confusion) presented sequentially.
- Each letter shown for 500 ms, blank screen for 2500 ms, total 3 s per trial.
- 2-Back: press MATCH when the current letter equals the one shown 2 steps earlier.
- No response required for non-matches (go/no-go format).
- Typical session: 20–40 trials for a quick version, 100+ for research-grade sensitivity.
- First N trials: no button shown (no comparison possible yet).

**Lure trials**: deliberate inclusion of letters that match at position N±1 (one step off). These are the hardest trials — require inhibition of a near-match. Reported separately in research but not currently tracked in this implementation.

## Scoring

- **Accuracy**: (hits + correct rejections) / total trials × 100%.
- **d-prime (d')**: signal detection measure — separates sensitivity from response bias. More informative than raw accuracy but requires computing hits and false alarms separately.
- **Reaction time** on correct trials: typical range 400–700 ms for 2-back.

| Performance (2-back, accuracy) | Level |
|---|---|
| > 90% | Excellent |
| 70–90% | Average |
| 50–70% | Below average |
| < 50% | Near chance |

## What the score reflects

- Higher accuracy → better working memory updating, attention, and cognitive control.
- Widely used in training studies (dual n-back): some evidence for near-transfer to similar tasks; far-transfer (to fluid intelligence) is contested and probably small.
- Sensitive to fatigue, stress, and sleep loss.

## Known confounds

- Weak correlation with other WM measures (see Kane & Conway above) — "N-back score" ≠ "working memory capacity score".
- Large practice effects: first 5–10 sessions show substantial improvement even without targeted training.
- Stimulus type matters: letters, spatial positions, colours all produce different baselines.
- Task-specificity: training effects generalise poorly to non-N-back tasks.
