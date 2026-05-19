# Go/No-Go Task

## What it measures

**Response inhibition** — the ability to withhold a prepared motor response when a stop signal appears. The task works by first establishing a strong prepotent "go" tendency (by making go trials frequent), then occasionally inserting "no-go" trials that require suppressing that impulse. It is a direct measure of impulse control.

Distinct from Stroop (which measures *conflict resolution* between competing representations) — Go/No-Go measures the pure *stopping* of a motor act.

## Original papers

- Donders, F.C. (1868/1969). On the speed of mental processes. *Acta Psychologica*, 30, 412–431. https://doi.org/10.1016/0001-6918(69)90065-1 (introduced the c-reaction paradigm, precursor to Go/No-Go)
- Verbruggen, F., & Logan, G.D. (2008). Response inhibition in the stop-signal paradigm. *Trends in Cognitive Sciences*, 12(11), 418–424. https://doi.org/10.1016/j.tics.2008.07.005

## Standard procedure

- Two stimulus types: Go (e.g. green circle, letter X) and No-Go (e.g. red circle, letter O).
- Go trials: 70–80% of all trials (critical — must outnumber no-go to establish prepotency).
- No-Go trials: 20–30%.
- Stimulus duration: 500–1000 ms. ITI: 1–2 s (shorter ITI = harder task).
- Response: button press on go, silence on no-go.
- Total trials: typically 100–200.

**Planned implementation:**
- Go stimulus: circle turns green → tap as fast as possible.
- No-Go stimulus: circle turns red → withhold tap.
- 150 trials, 75% go / 25% no-go, 3 blocks of 50.
- Duration: ~4 minutes.

## Scoring

- **Commission error rate**: false alarms on no-go trials (tapped when should have withheld). Primary measure — lower is better.
- **Omission error rate**: missed go trials. Indicates inattention or over-inhibition.
- **Go RT**: mean reaction time on correct go trials. Should be fast (< 500 ms) to confirm task engagement.
- **d-prime**: signal detection measure combining hit rate and false alarm rate.

| Commission error rate | Inhibition level |
|---|---|
| < 5% | Excellent |
| 5–15% | Average |
| 15–25% | Below average |
| > 25% | Poor or possible ADHD/impulsivity |

Note: error rates are heavily dependent on the go/no-go ratio. At 75/25 split, average adults make ~10–15% commission errors.

## What the score reflects

- Commission errors → impulsivity, failure to inhibit.
- Omission errors → inattention, over-caution.
- Sensitive to ADHD (elevated commission errors), sleep deprivation, alcohol, stimulant medications.
- Not the same as stop-signal task: Go/No-Go requires anticipatory inhibition (you already know it might be no-go); stop-signal requires reactive inhibition (you've already started moving).

## Known confounds

- Go/No-Go ratio: raising no-go proportion to 50/50 dramatically reduces commission errors (less prepotency to override). Must be held constant for valid comparisons.
- ITI: shorter gaps increase errors by preventing full cognitive reset.
- Stimulus salience: unclear or visually similar go/no-go stimuli increase errors via perceptual confusion, not true inhibition failure.
- Practice: first 20–30 trials show substantial learning; baseline should be stable.
