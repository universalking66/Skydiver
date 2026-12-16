# 🪂 Skydiver

**让 AI 帮你走查产品，又快又准。**

Fast AI-powered product walkthroughs with Skydive.

[简体中文](README.zh-CN.md) · [Agent skill](SKILL.md) · [Try it offline](#try-it-offline)

> 一句话发起 Mac 产品走查。Skydive 操作界面，Skydiver 截图取证、核对结果，生成可复现的 Bug 报告。

**一次指令，三次点击，21 秒发现一个隐藏 Bug。** 这是一次预埋故障演示的实测结果。

![Undo appears to work. A new edit leaves the total at 200 instead of 225.](docs/walkthrough.svg)

**One command. Three clicks. A hidden bug in 21 seconds.** Skydiver pairs desktop UI testing on macOS with screenshots, independent outcome checks and Markdown bug reports.

After Undo, the rows are back in order and the total still reads **200**. Change **50** to **75** and the total should rise to **225**. It stays at **200**. [See the four observations](examples/stale.json).

One seeded demo run took **21.04 seconds** from building the test window to the verdict. Timing varies. Missing evidence returns `BLOCKED`.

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
