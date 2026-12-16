# 🪂 Skydiver

**让 AI 帮你走查产品，又快又准。**

Fast AI-powered product walkthroughs with Skydive.

[English](README.md) · [走查 Skill](SKILL.md) · [先试离线版](#先试离线版)

> 一句话发起 Mac 产品走查。Skydive 操作界面，Skydiver 截图取证、核对结果，生成可复现的 Bug 报告。

**一次指令，三次点击，21 秒发现一个隐藏 Bug。** 这是一次预埋故障演示的实测结果。

![排序、撤销后合计都是 200，再改一个数，预期 225，实际仍是 200。](docs/walkthrough.svg)

**撤销后，合计还能跟着变吗？**

排序后点撤销，行序恢复了，合计仍是 **200**。再把 **50** 改成 **75**，合计应该变成 **225**，窗口却仍显示 **200**。Skydiver 独立计算预期值，发现了这处偏差。[查看四次记录](examples/stale.json)。

这次 Mac 自动化测试从编译临时窗口到得出结果共用 **21.04 秒**。实际耗时随任务而变。缺少操作记录时，程序会标为 `BLOCKED`。

## 先试离线版

只需 Python 3.9 或更高版本，不用登录，不占鼠标和键盘。

```sh
git clone https://github.com/universalking66/Skydiver.git skydiver
cd skydiver
python3 scripts/skydiver.py demo
```

第一次输出 `FAIL`，说明程序发现了预埋故障。再跑修复版，结果应为 `PASS`。

```sh
python3 scripts/skydiver.py demo --fixed
```

也可以按[样例](examples/healthy.json)填入同一用例的四次观测值，执行 `python3 scripts/skydiver.py check examples/healthy.json`。程序只核对数值和顺序，无法仅凭这些数据确认底层公式和故障原因。

## 在 Mac 上实际走查

需要可用的 [Skydive](https://openai.com/index/meet-skydive/)、第三方 [skydive-cli](https://github.com/Wangnov/skydive-cli) 和 Xcode 命令行工具里的 `swiftc`。按 CLI 的说明配置辅助功能和屏幕录制权限。

**实测会使用当前桌面。** 等鼠标和键盘空闲、私人窗口收好后再运行。应用 ID 只指定截图目标，无法限制 Skydive 操作其他窗口。工作时请用离线模式。

```sh
skydive status
python3 scripts/skydiver.py live
```

Skydive 在独立测试窗口里依次点击排序、撤销、改数。窗口记录每一步显示的数值，Python 独立核对结果。要测试修复版，单独运行 `python3 scripts/skydiver.py live --fixed`。

## 走查自己的应用

用 `run` 指定应用 ID 和一条操作指令。在空白的测试窗口里试用[文本导出示例](README.md#walk-through-another-app)。传入 `--file` 和 `--equals`，程序会检查新生成的 UTF-8 文件内容，比较时统一换行符。目标路径已有文件时会停止。只拿到截图的任务需要进一步核对。

- **PASS（0）**　结果符合预期。
- **FAIL（1）**　实际数据和预期不符。
- **BLOCKED（2）**　操作或证据不完整。先查看现场，再决定是否重试。

实测报告保存在 `~/.skydiver/runs/`，包含 Markdown 和已取得的截图、实验数据。CLI 另有截图缓存。Skydive 会处理操作指令和屏幕内容，Skydiver 不会自动上传报告或提交 Issue。分享前请检查指令、截图和路径。

## 当作 Skill 使用

把项目复制到新目录 `~/.codex/skills/skydiver`，也可以让支持 Skill 的 Agent 直接读取 [SKILL.md](SKILL.md)。

> 用 $skydiver 走查撤销后合计是否更新。只跑离线版，对比故障和修复样例，告诉我从哪一步开始不同。不要操作我的桌面。

欢迎贡献成对的故障样例和正常样例。请使用合成数据，提交前运行 `python3 -m unittest discover -s tests`。

[MIT 许可证](LICENSE) · 独立开源项目，与 OpenAI 和 skydive-cli 作者无隶属关系。
