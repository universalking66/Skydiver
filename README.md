# 🪂 Skydiver

**Fast macOS UI testing with [OpenAI Skydive](https://openai.com/index/meet-skydive/).**

**让 AI 帮你走查产品，又快又准。** 排序后撤销，行序恢复了。再改一个数字，合计还会跟着变吗？

[简体中文](README.zh-CN.md) · [Try it offline](#try-it-offline) · [Run on macOS](#watch-skydive-drive-a-mac) · [Codex skill](#use-as-an-agent-skill)

Skydiver is a desktop QA tool and [agent skill](SKILL.md). Skydive operates the app. Skydiver checks what changed and writes a Markdown bug report with the steps, expected result and evidence.

**One command. Three clicks. A hidden bug in 21 seconds.** In a Mac test window, Skydive clicked **Sort → Undo → Edit**. Undo restored the rows. Then `50` became `75` and the total froze at **200**. It should have been **225**.

![Sort, Undo and Edit in the macOS lab. The final total is 200 instead of 225.](docs/walkthrough.svg)

[Failing trace](examples/stale.json) · [Fixed trace](examples/healthy.json) · [How the check works](scripts/skydiver.py)

The two traces agree until the last edit. Skydiver recalculates the total from the recorded amounts. A screenshot alone leaves the verdict `BLOCKED`.

The **21.04 s** measurement covers one seeded run, from building the test window to the verdict. Timing varies.

## Try it offline

Replay the sample data with Python 3.9+ and its standard library. No Skydive account or desktop access required.

```sh
git clone https://github.com/universalking66/Skydiver.git skydiver
cd skydiver
python3 scripts/skydiver.py demo
```

The seeded bug produces `FAIL` (exit 1). The report shows the exact mismatch.

> **Change the first amount from 50 to 75**. Expected a total of **225**, observed **200**.

Replay the corrected fixture for `PASS` (exit 0).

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

Each live run creates a folder under `~/.skydiver/runs/` with `report.md`, the final screenshot (`frame.png`) when available and the lab observations (`trace.json`) for the built-in exercise. The CLI also keeps its own capture cache. Prompts, paths and images can contain sensitive information. Review them locally before sharing. Skydiver does not file issues or upload reports. Live instructions and screen content are handled by Skydive.

## Use as an agent skill

Copy this folder to a new `~/.codex/skills/skydiver` directory or point your agent to [SKILL.md](SKILL.md). Try this prompt.

> Use $skydiver to check whether a total still updates after Undo. Replay both offline fixtures and explain the first difference. Leave my desktop alone.

Contributions are welcome. A small failing fixture paired with a passing control is a useful starting point. Use synthetic data and run `python3 -m unittest discover -s tests`.

[MIT](LICENSE) · Independent project. Unaffiliated with OpenAI or the maintainers of skydive-cli.
