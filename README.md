# Launch Film

Make a product launch video from a repo, a screen recording or a rough cut. Give your agent a real product moment to work with. It can plan the shots, build the animation, time the sound and check the exported film.

[Watch Uncover Anything](https://x.com/ItsCuthulhu/status/2137633634651611260) · [Watch Genealogy Agent Skills](https://x.com/ItsCuthulhu/status/2136992124209901885) · [Watch BloodBag](https://x.com/ItsCuthulhu/status/2137604285655286240)

![Animated five-second example. One spreadsheet flips from $48,000 to $84,000 in the same cell position on two sheets. A question leads to the product name and action.](examples/teaser.gif)

*An editable, silent example rendered by the included Python script. The original films are linked above.*

## Install

```sh
npx skills add ItIsCuthNotCup/launch-film --skill launch-film
```

Or [download the repository](https://github.com/ItIsCuthNotCup/launch-film/archive/refs/heads/main.zip) and copy the inner [launch-film](launch-film) directory into your agent's skills folder. For Codex, use `~/.agents/skills/launch-film/`. The instructions work without the optional Python helpers.

## Give it a product

> Use $launch-film on this repo. Run the demo with fictional data. Show me the smallest change that would make someone want to try it. Make a 24-second square launch video and a five-second teaser. Render both MP4s, verify the exports, and leave the timeline and captions editable.

**Already have a cut?** Attach it and try this.

> Use $launch-film to recut this for someone watching on mute. Keep the existing logo, voice and launch date. Show the problem in the opening frame. Give the result time to land. Export the new cut and explain what you changed.

**Making a concept film?** Try the [30-second pendulum example](launch-film/references/concept-films.md) and browse [126 OpenAI and Anthropic video references](launch-film/references/launch-references.csv). The guide walks through the original brief, the timing of two prompts, the physical animation and the final chord.

## See how the films work

| Film | Decision you can reuse |
| --- | --- |
| [Uncover Anything](launch-film/references/cuts.md#uncover-anything--a-five-second-teaser) | Keep the same cell in place while the number changes. Save the explanation for the full demo. |
| [Genealogy Agent Skills](launch-film/references/cuts.md#genealogy-agent-skills--a-38-second-launch) | Make one changed letter carry a family-history question. See all six movements in the 38-second timeline. |
| [BloodBag](launch-film/references/cuts.md#bloodbag--a-developer-opening) | Show the command and the wait in one frame. |
| [The Starry Night](launch-film/references/field-notes.md#one-case-in-66-seconds) | Teach viewers a simple visual test, then let them check the result themselves. |

[Read the skill](launch-film/SKILL.md) · [Explore the 100-launch study and its limits](launch-film/references/field-notes.md) · [Follow the production workflow](launch-film/references/production.md)

## Render the example

From the repository root with Python 3.10+ in a virtual environment, run the following.

```sh
python3 -m pip install "Pillow>=11" "av>=15"
cp launch-film/assets/teaser.json brief.json
python3 launch-film/scripts/teaser.py teaser.mp4 --brief brief.json --size 1080x1080
python3 launch-film/scripts/check_cut.py teaser.mp4 --at 0,.5,1.3,2,3,4 \
  --expect-seconds 5 --expect-size 1080x1080 --out frames.jpg --report check.json
```

Edit `brief.json` with your own words, colors and two values. Choose a fresh output name on each run. The example renders 150 frames of silent H.264 video. You can also use `--size 1920x1080` or `--size 1080x1920`. The agent builds longer edits in your project's production tools. Add `--require-audio` to check a finished film with sound. These scripts operate on local files and never post anything.

For a closer look at an edit, add `--cuts 1.3,2,3 --cut-out cuts.jpg` to the checker. Each row shows three consecutive frames around a cue, labeled with the actual presentation times.

Created by [Jacob Cuthbertson](https://x.com/ItsCuthulhu). The linked films, recordings and third-party source material remain with their respective owners.
