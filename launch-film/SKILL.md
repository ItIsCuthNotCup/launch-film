---
name: launch-film
description: Make or recut product launch videos, software demos, independent concept films and short teasers from a repo, recording, screenshots or product brief. Use for story, motion design, sound, captions, rendering and final export checks, especially for social launches.
---

# Launch Film

Find the smallest change worth showing a stranger. Make that change visible, let the viewer understand it, then name the next action. When asked for a video, deliver a playable cut and its editable source. For a critique or script request, stay at the requested stage.

## Find the shot

- Inspect the product, current build and supplied footage. Run a safe example or use a supplied recording. For a recut, log the first intelligible action, the payoff and the first moment someone can identify the product. Check once muted at phone size, then listen.
- Write one sentence in the viewer's words. “I have two totals in one workbook. Which one did we send?” Pair it with a real input, an observable product action, the changed output and one useful consequence. Keep the exact case, version, source and manual steps with the project. Label demonstration data and reconstructed interfaces.
- Sketch three first frames using the same case. Try the result, an unresolved choice, and a familiar task interrupted. Choose the frame with the clearest subject, least prerequisite knowledge and strongest later answer. Test the opening still without the post caption.
- If the product is hard to see, give it a physical or visual subject. A changed letter, an invoice, an empty seat or a failed job can carry the story. If the product already makes the point visually, show it directly.

## Choose a shape

Read [the real cuts](references/cuts.md) for shot timings and production decisions from Uncover Anything, Genealogy Agent Skills and BloodBag. Adapt the timing to the material.

| Need | Starting point |
| --- | --- |
| Five-second teaser | Show two states in the same place, withhold the explanation, hold name and date or action. Use the [editable starter](references/production.md#render-a-five-second-comparison) when it fits. |
| Short product demo | Make one problem visible, run one action, compare the result and give one way to try it. |
| Concept film | Start with one physical subject and give it two observable changes. Label staged output. See the [30-second example and 126 reference posts](references/concept-films.md). |
| Human story | Open on a specific question or experience. Connect it to a concrete product action before expanding to the wider toolkit. |
| Investigation | Teach a rule the audience can check by eye. Run the product. Show the same rule applied to the result, test a plausible objection and state what remains uncertain. |
| Recut or breakdown | Keep a timecoded before/after log. In a breakdown, show the edit inside a clock or timeline so viewers can follow each decision. |

For reference research and the 100-launch sample, see [field notes](references/field-notes.md). Inspect actual footage when available. Distinguish samples, thumbnails and complete viewings. Keep post views separate from plays, completion and conversion.

## Build the film

1. Follow the user's stack, visual identity, runtime, platform and formats. Read [production](references/production.md) for the cue sheet, rendering workflow, sound and checks. Use the project's existing editor or build a small deterministic timeline. Keep shot times, source crops, copy, colors and audio cues editable.
2. Time the **recorded** narration. For each shot, specify what appears, what moves, what we hear, the evidence behind it and what the viewer now knows. Cut repeated claims. Introduce a subject before referring to it. Let the viewer see the result before the voice explains it.
3. Render the opening, the change, the payoff and the end card at low resolution. Check them together at feed size. Revise the weakest beat before the full render. Preserve a position, edge, letter or selection through the transition. Spend motion on what changed. Let the answer sit still.
4. Reproduce commands, screens and results accurately. Give illustrative footage a clear role. Keep conditions visible at the moment they affect the claim. For a benchmark, match the work and environment. For a discovery, check prior work and credit it. Name the steps performed outside the product.
5. Use original or authorized audio. Line up transients with the action, leave room around narration and give a teaser its own ending. Keep the story readable muted. Recompose each aspect ratio, including captions and the closing action. Preserve exact release copy and check every destination.

## Verify and deliver

Run the [export checker](scripts/check_cut.py) on each local master. Paths below are relative to this skill directory. Use new output paths, actual cues and the intended format. Omit the audio requirement for a silent cut.

```sh
python3 scripts/check_cut.py film.mp4 --at 0,.5,1,3,6,10,14,19,22 \
  --expect-size 1080x1080 --expect-seconds 24 --require-audio \
  --out review.jpg --report review.json
```

For a cut or a precise music cue, add `--cuts 3.125,6,14.5 --cut-out cuts.jpg` with the actual times. Each row shows the previous frame, the first frame on or after the cue and the next frame. Look for a stray flash, a jump in position or a title that disappears early.

Inspect the strip and watch the intervening action with sound. Check legibility, factual accuracy, clipping, captions, privacy and rights. Ask a fresh viewer what changed, how the product helped and what they would do next. Recut where their account diverges. Report any review you could not perform.

Deliver the requested masters, editable project, rebuild command, captions when applicable, source credits and material limits. Keep unrelated data, private records and unused assets out of the handoff. Publishing the film is a separate action requiring the user's direction.
