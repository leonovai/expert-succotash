# Simple Reaction Time (SRT)

## What it measures

Speed of elementary sensory-motor processing — the time between detecting a stimulus and executing a response. Reflects three things: how fast neural signals travel, how well attention is sustained, and general neural efficiency. Often used as a baseline against which more complex reaction time measures are compared.

## Original papers

- Donders, F.C. (1868/1969). On the speed of mental processes. *Acta Psychologica*, 30, 412–431. https://doi.org/10.1016/0001-6918(69)90065-1
- Kosinski, R.J. (2008). A literature review on reaction time. Clemson University. http://www.cognaction.org/cogs105/readings/clemson.rt.pdf

## Standard procedure

- One stimulus (light or circle turns green), one response (button press).
- Inter-trial interval: randomised 1–3 s to prevent anticipation.
- Practice trials: 5–10 to stabilise performance.
- Test trials: 20–100. Anything under 20 has poor reliability.
- Trials with RT < 100 ms (anticipation) or > 2000 ms (lapse) are typically excluded.
- Primary score: **median RT in ms** (preferred over mean — less sensitive to outliers).

## Scoring

| Performance level | RT (ms) |
|---|---|
| Excellent | < 200 |
| Good | 200–250 |
| Average | 250–300 |
| Below average | > 300 |

Population norms for healthy adults (18–30): ~220–250 ms. RT peaks (fastest) around age 24, slows ~1–2 ms per year thereafter, accelerates decline after 50.

## What the score reflects

- Faster = better neural conduction speed, attention, and arousal.
- Highly sensitive to sleep deprivation, alcohol, fatigue, and stimulants.
- Coefficient of variation (SD/mean) measures consistency — high intra-individual variability can indicate attentional lapses even when mean is normal.

## Variants implemented / planned

- **Simple RT** (current): single stimulus, single response.
- **Choice RT** (planned): two stimuli, two responses — adds discrimination cost (~20–80 ms slower than SRT, per Hick's Law).
- **Premature click tracking** (current): any tap during the wait phase is recorded as a false start.

## Known confounds

- Motivation and attention: even small lapses inflate RT significantly.
- Practice effects: large improvement across the first 10–20 trials.
- Stimulus intensity: brighter/louder stimuli produce faster responses.
- Time of day: alertness peaks midday, RT is slower early morning and late evening.
- Predictable intervals: if wait time is fixed, participants time the stimulus and respond early (anticipation).
