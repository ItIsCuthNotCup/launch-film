# How to direct a concept film

A good test for an abstract product is whether you can tell its story with one object and two verbs. Pick an object that can visibly do both things. A pendulum can **play** a note on each pass and **draw** the path it just took. A folded map can **find** a route and **reveal** how much steeper the shortcut is.

## Establish what the viewer is seeing

Verify the model or product name against its maker's release page. If the brief uses another name, keep the requested title for the concept, flag the difference and make a second title card when useful. Label the film in the opening frame so a repost keeps the context. Do not add an availability date, benchmark, affiliation or access claim without evidence.

Separate the request from the production record. For an authentic demonstration, retain the input, exact output, tool version and edits. For a concept, write down which shots were staged and what made the picture and sound. An animated prompt followed by a render can easily be mistaken for a real product run. Make that distinction explicit in the film and the accompanying copy.

## What to look for in references

The [reference log](launch-references.csv) covers 126 video posts from six OpenAI and Anthropic accounts found via the [Animatiq directory](https://animatiq.ai/launch-directory). The posts span July 2025 to November 2026 and include product, research and developer videos. AI reviewers inspected 12 sampled frames per video and a denser set of 48 for 20 of them. The log lists the posts and actual sample times. Each row has one interpretive opening category. A video can show a person using a product, so check the frames before drawing conclusions.

| Opening subject | OpenAI | Anthropic |
| --- | ---: | ---: |
| Product or interface | 39 | 30 |
| Person | 21 | 5 |
| Object | 8 | 6 |
| Abstract form | 9 | 2 |
| Landscape | 1 | 4 |
| Type | 1 | 0 |
| **Total** | **79** | **47** |

More than half of these videos start on the product. For a tool with a clear interaction, start by trying the action itself. For an abstract capability, study how the subject survives a change in scale or medium. These are visual observations from a selected sample. They cannot establish audience response, exact cut times between samples, sound design or a brand rule.

- In [Terra](https://x.com/OpenAI/status/2114780711664398349), look for the tram in a street around 6 seconds, in the modeling sequence around 13 seconds and in a hand around 24 seconds. What detail would let a viewer recognize your subject across three scales?
- In [Fable 5.2](https://x.com/claudeai/status/2119867114450268322), compare the ridge in the opening with the title near 14 seconds. Where could the outline of your opening image return?
- In [Sonnet 5.5](https://x.com/claudeai/status/2104633115620823187), look at the circular window and the gauges before the window returns around 8 seconds. Try a cut that preserves shape while changing material.
- In the [Astra teaser](https://x.com/ChatGPT/status/2095597502368284748), compare how crowded the middle of the image is at 0, 5.5 and 15 seconds. Leave room for the name before putting it on screen.

When studying a new set, save the source URL, date, duration, inspected times and a literal description separately from your proposed edit. Check whether multiple posts use the same footage. Review promising cuts more densely, with authorized audio when available. Use original assets, lettering and music.

## Worked example · Make gravity play music

[OpenAI's Voyager introduction](https://openai.com/index/voyager/) connects GPT-Ada's name to Ada Lovelace's idea that a calculating machine could compose music. That connection suggests a more specific opening than a general claim about intelligence.

> Use $launch-film to make a 30-second independent concept for GPT-Ada. Open on a blue glass pendulum. Type “Make gravity play music.” Give each pendulum a note. Then type “Leave a trail.” Let the path of the movement draw the ending. Use an original score, no narration and no release claims. Deliver square and wide MP4s, an editable timeline and a check of the exported cuts.

| Seconds | Picture | Reason for the edit |
| --- | --- | --- |
| 0–2.875 | A single pendulum swings between the two parts of the title. Mark it as an independent concept. | Establish a recognizable object before asking it to change. |
| 2.875–5 | Type the first prompt. Leave the completed line still. | Let a muted viewer predict the next shot. |
| 5–8.75 | Move along 25 pendulums as their first center crossings follow the notes. | Use a moving highlight and a floor ring to make each note visible. |
| 8.75–10.375 | Cut overhead. | Show the wave that was hidden by the first angle. |
| 10.375–12.5 | Place the second prompt over the moving array. | The instruction only makes sense after the viewer has seen the motion. |
| 12.5–15 | Dim the room on the bass entrance. Retain the camera and show recent paths. | Let the viewer see where the luminous lines came from. |
| 15–17.5 | Move inside a ribbon of particles. | Fill the frame with the material that will draw the next shape. |
| 17.5–25 | Pull back until the curves make a rotating flower. | Give the second prompt a result worth waiting for. |
| 25–26.55 | Gather the trails into one point as the music falls away. | Return to the opening shape. |
| 26.55–30 | Resolve the chord and hold the title and concept credit. | Give the closing frame enough time to read. |

Here the prompts are staged. Python and Metal render the pendulums and particles. Sound supplies the original music and effects. The first crossings are spaced at 60 ÷ 96 ÷ 4 = 0.15625 seconds. Set crossing number *i* at 5 + 0.15625 × *i* seconds, counting from zero. Compute every time from the origin. Rounding the interval to five frames at 30 fps would put the last crossing a quarter second late.

Render the wide and square cameras separately. Preserve the swing clearance, keep the prompt inside the frame and check the name at phone size. Run the [checker](../scripts/check_cut.py) with `--cuts 2.875,5,8.75,12.5,15,17.5,26.55 --cut-out cuts.jpg`. Inspect each row and play the transitions at normal speed. A passing report can still contain a bad visual edit.
