# Eriksen Flanker Task

## What it measures

**Attentional conflict resolution** — the ability to focus on a central target stimulus while ignoring flanking distractors that elicit a competing response. When flankers point in the opposite direction to the target (incongruent), they activate the wrong response automatically, and the brain must detect this conflict and suppress it. The cost of doing so shows up as slower RT and/or more errors on incongruent trials.

Closely related to Stroop, but the mechanism is spatial rather than semantic: conflict arises from spatial competition between stimuli, not from the automatic meaning of words.

## Original papers

- Eriksen, B.A., & Eriksen, C.W. (1974). Effects of noise letters upon the identification of a target letter in a nonsearch task. *Perception & Psychophysics*, 16(1), 143–149. https://doi.org/10.3758/BF03203267

## Standard procedure

**Eriksen & Eriksen (1974) original:**
- Target: central letter (H or S) requiring left or right button press.
- Flankers: 3 letters on each side of the target.
- Conditions: congruent (HHHHHHH), incongruent (SSSSHSSS), neutral (XXX H XXX).
- Flanker-target distance: 0.5–2° visual angle (critical; closer flankers → bigger effect).

**Arrow version (modern standard, planned implementation):**
- Stimuli: ← ← → ← ← (5 arrows, respond to center).
- Congruent: all arrows point same direction (→ → → → →).
- Incongruent: flankers point opposite (← ← → ← ←).
- Neutral (optional): lines instead of flankers (– – → – –).
- 4 directions × 2 conditions × ~24 reps = ~96–120 trials.
- Duration: ~4–5 minutes.
- Response: left/right button for left/right center arrow.

## Scoring

- **Flanker effect (RT)**: mean RT incongruent − mean RT congruent. Primary measure. Lower is better.
- **Flanker effect (accuracy)**: error rate incongruent − error rate congruent. Secondary.
- **Reaction time per condition**: congruent, incongruent, neutral.

| Flanker effect (ms) | Attentional control |
|---|---|
| < 30 | Excellent |
| 30–75 | Good |
| 75–120 | Average |
| > 120 | Below average |

Typical range in young adults: 50–100 ms with arrow stimuli.

## What the score reflects

- Larger flanker effect → more difficulty suppressing spatial distractor interference.
- Sensitive to ADHD, aging, and stress.
- Correlates with measures of conflict monitoring in anterior cingulate cortex (widely used in EEG/ERP research).
- Neutral condition (if included) allows separating "facilitation" (congruent faster than neutral) from "interference" (incongruent slower than neutral).

## Known confounds

- Target-flanker distance: must be standardized across sessions — smaller distance = larger effect.
- Practice effects: effect shrinks over many trials as participants learn to narrow attentional focus.
- Stimulus type: letters produce smaller effects than arrows (arrows have direct response associations).
- Proportion of incongruent trials: higher proportion → adaptation → smaller effect.
- Age: older adults show larger effects; children show even larger effects (attentional control still developing).
