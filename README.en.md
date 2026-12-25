# Godot Game Studio · An AI game development skill for indie creators

**Pitch the one moment a player will tell a friend about. Then build the room where it happens.**

[简体中文](README.md) · [Install](#install) · [Combat experiments](#run-the-combat-experiments) · [Skill entry point](skills/godot-indie-studio/SKILL.md)

Godot Game Studio brings eight creative and engineering roles into one Agent Skill for **Godot 4 and browser games**. Built around 2D action games and roguelites, it combines game design, combat balance, art direction, sprite processing and playtesting. The working guides are written in Chinese.

![Shadow Ferry, an interactive concept in which a thread pins a heron's shadow into a bridge](examples/shadow_ferry/hold.png)

### Shadow Ferry

One needle can pin a heron’s shadow to the river. Cross the bridge and reach the gate before it closes, or pull the needle and let a boat carrying medicine pass. The needle stays on the bank where you planted it.

That single rule gives the player a dilemma, the ferryman a reason to speak and the artist a reason to save vermilion for the thread. [See the other choice](examples/shadow_ferry/cut.png) or [save the standalone HTML](https://raw.githubusercontent.com/Carbon-Glitch/Godot-game-studio/main/examples/shadow_ferry/index.html) and open it locally. This is a two-state concept study with Chinese dialogue.

## Install

With Node.js and the [Skills CLI](https://github.com/vercel-labs/skills), select your agent when prompted.

```bash
npx skills add Carbon-Glitch/Godot-game-studio --skill godot-indie-studio
```

For manual installation, [download the repository](https://github.com/Carbon-Glitch/Godot-game-studio/archive/refs/heads/main.zip) and copy the entire [godot-indie-studio](skills/godot-indie-studio) directory into your agent's skills folder. Common locations include `~/.codex/skills/` and `~/.claude/skills/`.

Open a project and try this prompt.

```text
Use $godot-indie-studio. Players keep standing still after they unlock a new weapon.
Inspect the existing enemies and weapons. Find a reason to change position.
Compare two approaches in the same room, implement one and show me what happened.
Reply in English.
```

## Call only the roles you need

| Role | A decision it helps you make |
|---|---|
| [Lead designer](skills/godot-indie-studio/references/roles/lead-designer.md) | Which signature moment deserves to appear in the opening minute? |
| [Systems designer](skills/godot-indie-studio/references/roles/systems-designer.md) | In what situation would the player pick the other option? |
| [Balance designer](skills/godot-indie-studio/references/roles/balance-designer.md) | Which damage breakpoint changes the fight? |
| [Narrative designer](skills/godot-indie-studio/references/roles/narrative-writer.md) | How does an NPC remember a choice without explaining it? |
| [Combat designer](skills/godot-indie-studio/references/roles/combat-designer.md) | Did the follow-up miss because of timing or distance? |
| [Level designer](skills/godot-indie-studio/references/roles/level-designer.md) | What does this room teach without a pop-up? |
| [Art director](skills/godot-indie-studio/references/roles/art-director.md) | Does the silhouette still read at game scale? |
| [Lead programmer](skills/godot-indie-studio/references/roles/lead-programmer.md) | Does the production build behave like the development build? |

## Run the combat experiments

From the repository root, run these commands with Python 3.

```bash
python skills/godot-indie-studio/scripts/studio_lab.py timing examples/combat/combo.json
python skills/godot-indie-studio/scripts/studio_lab.py compare examples/combat/combat.json
```

The first example lands inside the timing window by four ticks but falls short by six distance units. The second reads paired Godot 4.7.2 probe reports. At 14 HP, two hits for 7 cleared the target. Two hits for 6 left it alive with 2 HP. The examples replay the analysis of saved data. To record your own run, see the [tool guide](skills/godot-indie-studio/references/tooling.md).

## Production tools

- [Godot](skills/godot-indie-studio/references/platforms/godot.md) covers import checks, GDScript checks, Resource export and InputMap replay. Use an installed Godot engine for live runs.
- [Web](skills/godot-indie-studio/references/platforms/web-playtest.md) uses Node.js and Playwright for keyboard and mouse sequences, snapshots, screenshots and browser errors. Assertions need an adapter to the actual game state.
- [Art production](skills/godot-indie-studio/references/art/pipeline.md) uses Pillow for recipe-based slicing, authored pivots, atlases and preview galleries. The Godot importer creates SpriteFrames, visual scenes, StyleBoxTexture and Theme resources. Image generation uses your host's available tools.
- [Experiments](skills/godot-indie-studio/references/workflows/experiments.md) compare timing, paired observations and frame differences. Player preference still calls for human playtesting.

[Source notes](skills/godot-indie-studio/assets/source-index.json) · [Report an issue](https://github.com/Carbon-Glitch/Godot-game-studio/issues)
