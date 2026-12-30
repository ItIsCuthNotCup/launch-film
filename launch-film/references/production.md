# From source to master

## Build an editable timeline

Start with a clean project directory outside the installed skill. Keep the original recordings, approved typefaces and rights notes separate from exports. Save the exact product revision, input and relevant output. For an agent tool, capture one successful run with the actual invocation. Strip personal paths, identifiers, tokens, notifications and unrelated tabs before recording.

Write the timeline in seconds for narration and integer frames for rendering. Use an exclusive out point so one shot ends exactly where the next starts. Convert a cue at time t to round(t × fps). Compute each boundary from absolute time to avoid rounding drift.

Here is a fictional 24-second edit. Replace the copy, footage and timings together.

| Time in seconds | Picture and movement | Sound | What the viewer can verify |
| --- | --- | --- | --- |
| 0–3 | Hold a misspelled query above an empty result. Highlight one character. | One key, then air | Which search failed |
| 3–6 | Name the product beside the same query. | Product name once | Which tool is working |
| 6–11 | Run the real alternate-spelling action. Leave the query pinned. | Click on release, soft response on first result | Which step produced the suggestion |
| 11–16 | Place the two spellings on one baseline. Reveal the matched record. | Let the result lead the narration | What changed and what the match says |
| 16–20 | Expose one remaining uncertainty. | Brief pause | What still needs checking |
| 20–24 | Hold a single action and a readable destination. | Finish the phrase cleanly | Where to try it |

Use a screen recording for an interaction, a typeset reconstruction for a dense output, or a custom scene for a concept. For a code render, keep source coordinates and the camera transform together. Project annotations through the same transform as the underlying record so a highlight never slides off its subject. For a changing word, measure the common prefix and suffix once, reserve the larger middle width, then animate only the replacement glyphs. For a match cut, align the subject on both sides before changing color or scale.

Start at preview resolution. Render frames just before, on and after each cut, plus a real-time preview of the most involved transition. A legible still can pass while the words move too fast to read. Test full motion at phone size. If an important detail fails, remove competing material or reframe the source before making the type smaller.

### Practical render choices

- In a running app, capture the real action with demo data. Set the viewport deliberately and let the cursor rest clear of the result. Use crops from that take to return to the same location.
- For an existing motion project, keep its editor and assets. A Bloodshot scene can use numbered plates and a frame timeline, as in the genealogy launch. A Python and Skia scene can draw each frame from source coordinates, as in the spreadsheet demo. Both benefit from a shared timing table.
- When generating a bespoke film from scratch, implement each shot as a function of local time, the viewport and a small set of source inputs. Use a single outer clock, render a quiet picture master, then mux a separate mix. A 24-second 30 fps export contains 720 frames. A five-second export contains 150.
- For wide and square, plan the relationship between subjects again. A left/right comparison may become two stacked sheets. For vertical, keep critical text clear of player controls. When the two cuts share sound, align their scene boundaries.

## Render a five-second comparison

The optional tools need Python 3.10 or newer, Pillow 11 or newer, and PyAV 15 or newer with H.264 encoding. The GIF path only needs Pillow. Run from the installed skill directory or adjust the paths. Put outputs in a new project. These commands use a POSIX shell.

```sh
mkdir -p ../film-test
python3 -m venv ../film-test/.venv
. ../film-test/.venv/bin/activate
python3 -m pip install "Pillow>=11" "av>=15"
cp assets/teaser.json ../film-test/brief.json
python3 scripts/teaser.py ../film-test/teaser.mp4 --brief ../film-test/brief.json --size 1080x1080
python3 scripts/teaser.py ../film-test/preview.gif --brief ../film-test/brief.json --size 768x432
```

Edit the copied [brief](../assets/teaser.json). Replace both titles, values, source labels, tag, question, product and action. Choose clearly contrasting hex colors. The same text size fits both values. Supply a local licensed typeface with `--font path/to/font.ttf` for brand typography and language coverage. Check rendered glyphs manually. The sample is a **silent motion study**. Its spreadsheet layout suits short paired values. Build a different scene for another kind of story. The starter writes new files and refuses existing output paths.

## Sound, captions and delivery

Make a rough voice recording before polishing the picture. Place sentence onsets and breaths on the timeline. Keep actual speech at a natural rate. Trim copy before compressing narration. Use the user's authorized audio workflow for original sound. A key click can establish the action, a paper sound can mark a source change and a brief drop in the score can let a result land. Align a sound's transient peak, which may be well after the start of its audio file, to the intended frame. Test on small speakers.

Spot captions to the performed speech. Keep units and names together. Check the optional subtitle track with the burnt-in text to avoid duplicates. If a player will cover the controls or CTA, revise the composition. Rehearse a teaser ending separately so the last note has time to decay.

With a picture master and a finished mix of matching duration, this optional FFmpeg command preserves the encoded picture. Check durations before muxing and repair mismatches at the source.

```sh
ffmpeg -n -i picture.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart launch.mp4
```

Run [check_cut.py](../scripts/check_cut.py) on the **export**. For the silent starter, run the following from the skill directory.

```sh
python3 scripts/check_cut.py ../film-test/teaser.mp4 --at 0,.6,.9,1.4,2.1,2.7,3.6 \
  --expect-size 1080x1080 --expect-seconds 5 \
  --out ../film-test/frames.jpg --report ../film-test/check.json
```

To see both sides of an edit, add `--cuts 1.4,2.1,2.7 --cut-out ../film-test/cuts.jpg`. Times are seconds from the first displayed frame. The middle image is the first frame at or after each cue. The outside images are its immediate neighbors. The JSON report records their actual times in `cut_times`. A cue without both neighbors fails the check and the strip is withheld. Use `--at 0` for the opening frame. The checker only samples the cuts you specify.

For a finished mix add `--require-audio`. The checker decodes timestamped video frames, samples the first frame at or after each requested cue and includes the last frame. It reports unreachable cue times, measured video duration, audio stream count and normalized decoded sample peak. Size mismatch, a duration error exceeding one average frame, a decoding error or missing or silent required audio causes a nonzero exit. A sample peak does not measure perceived loudness or true peak. Review sync, transitions, flashing, captions, contrast, claims, spelling and the final destination yourself. State which checks actually ran.
