# Skydiver 走查

**Fast desktop QA with Skydive. Verify the result after the click.**

[简体中文](README.zh-CN.md) · [Agent skill](SKILL.md) · [Try it offline](#try-it-offline)

![Undo appears to work. A new edit leaves the total at 200 instead of 225.](docs/walkthrough.svg)

**One command. Three clicks. Four observations.** In one Mac run, Skydiver caught a seeded bug in **21.04 seconds**, including building the test window, running Skydive and preparing the verdict. This is a single demo run. Timing varies and incomplete runs are reported as `BLOCKED`.

The rows look perfect after Undo. So does the total. Skydiver changes one input and recomputes the expected total independently. The test window still shows **200** when it should show **225**. [See the four observations](examples/stale.json).

## Try it offline

Python 3.9+ and the standard library. No setup, account or desktop control.

```sh
git clone https://github.com/universalking66/Skydiver.git skydiver
cd skydiver
python3 scripts/skydiver.py demo
```

The first run intentionally returns `FAIL` (exit 1). Try the corrected fixture next.

```sh
python3 scripts/skydiver.py demo --fixed
```

Replay your own observations for this exact exercise with `python3 scripts/skydiver.py check examples/healthy.json`. The checker uses the numbers you supply. It does not infer a formula or diagnose its source.

## Watch Skydive drive a Mac

Live runs need macOS, [Skydive](https://openai.com/index/meet-skydive/), and the independent [Wangnov/skydive-cli](https://github.com/Wangnov/skydive-cli) on PATH. Follow its setup instructions for Accessibility and Screen Recording. The lab also uses `swiftc` from Xcode Command Line Tools.

**Live mode uses your desktop.** Close private windows and wait until the mouse and keyboard are free. The bundle ID selects a capture window. It does not sandbox the agent. Use the offline demo while working.

```sh
skydive status
python3 scripts/skydiver.py live
```

A temporary native window opens. Skydive clicks **Sort → Undo → Edit**. The lab records displayed values after each action. Python checks the observations against the expected order and total. Run `python3 scripts/skydiver.py live --fixed` separately to try the corrected lab.

## Walk through another app

Start in a disposable test window. Specify one bounded task. This example asks a text editor to create a **new** file and verifies its contents separately.

```sh
python3 scripts/skydiver.py run com.apple.TextEdit \
  "Only in the empty TextEdit test window, save the exact plain text Skydiver with no final newline as ~/Desktop/skydiver-test.txt. Stop if the file exists or another window is needed." \
  --file "$HOME/Desktop/skydiver-test.txt" --equals Skydiver
```

The comparison reads UTF-8 and normalizes line endings. An existing destination blocks dispatch. Without both verification flags, the tool captures a frame for review and reports `BLOCKED`. Custom workflows beyond this file check need independent evidence from the user or agent.

- **PASS · 0**  the observed outcome matched.
- **FAIL · 1**  an observed value differed.
- **BLOCKED · 2**  evidence or setup was incomplete. Check state before repeating an action.

Live reports land under `~/.skydiver/runs/`. Each run stores Markdown plus the available window frame and lab trace. The CLI also keeps its own capture cache. Prompts, paths and images can contain sensitive information. Review them locally before sharing. Skydiver does not file issues or upload reports. Live instructions and screen content are handled by Skydive.

## Use as an agent skill

Copy this folder to a new `~/.codex/skills/skydiver` directory or point your agent to [SKILL.md](SKILL.md). Try this prompt.

> Use $skydiver to check whether a total still updates after Undo. Replay both offline fixtures and explain the first difference. Leave my desktop alone.

Contributions are welcome. A small failing fixture paired with a passing control is a useful starting point. Use synthetic data and run `python3 -m unittest discover -s tests`.

[MIT](LICENSE) · Independent project. Unaffiliated with OpenAI or the maintainers of skydive-cli.
