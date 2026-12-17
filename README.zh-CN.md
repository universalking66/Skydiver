# 🪂 Skydiver

**用 [OpenAI Skydive](https://openai.com/index/meet-skydive/) 做 Mac 产品走查，又快又准。**

[English](README.md) · [先试离线版](#先试离线版) · [在 Mac 上实测](#在-mac-上实际走查) · [用作 Codex Skill](#当作-skill-使用)

Skydive 操作界面，Skydiver 独立核对结果，把复现步骤、预期值、实际值和截图整理成 Markdown 报告。你可以用命令行运行，也可以让 Codex 读取[走查 Skill](SKILL.md)。

## 排序后点撤销，合计还能跟着变吗？

**一次指令，三次点击，21 秒发现一个隐藏 Bug。** 在这次预埋故障的 Mac 实测里，Skydive 依次点击「排序」「撤销」「改数」。撤销后，行序和合计都对。把第一行的 `50` 改成 `75`，合计应该变成 **225**，窗口却仍显示 **200**。

![排序、撤销、改数。最后一步合计应为 225，实际仍是 200。](docs/walkthrough.svg)

[查看故障记录](examples/stale.json) · [对比修复记录](examples/healthy.json) · [查看校验代码](scripts/skydiver.py)

两份记录直到最后一步才出现差异。Skydiver 会用记录里的数值重新求和，再和窗口显示的合计比较。只有截图、缺少独立证据时，结果会标为 `BLOCKED`。

这次实测从编译临时窗口到得出结果共用 **21.04 秒**，其他任务的耗时会有差异。

## 先试离线版

用 Python 3.9 或更高版本回放样例，不用登录或安装 Skydive，不占鼠标和键盘。

```sh
git clone https://github.com/universalking66/Skydiver.git skydiver
cd skydiver
python3 scripts/skydiver.py demo
```

第一次输出 `FAIL`（退出码 1），报告会指出改数后合计应为 225，实际为 200。再跑修复版，结果应为 `PASS`（退出码 0）。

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

每次实测都会在 `~/.skydiver/runs/` 下新建目录，保存报告 `report.md` 和取得的最终截图 `frame.png`。内置实验还会记录各步数值 `trace.json`。CLI 另有截图缓存。Skydive 会处理操作指令和屏幕内容，Skydiver 不会自动上传报告或提交 Issue。分享前请检查指令、截图和路径。

## 当作 Skill 使用

把项目复制到新目录 `~/.codex/skills/skydiver`，也可以让支持 Skill 的 Agent 直接读取 [SKILL.md](SKILL.md)。

> 用 $skydiver 走查撤销后合计是否更新。只跑离线版，对比故障和修复样例，告诉我从哪一步开始不同。不要操作我的桌面。

欢迎贡献成对的故障样例和正常样例。请使用合成数据，提交前运行 `python3 -m unittest discover -s tests`。

[MIT 许可证](LICENSE) · 独立开源项目，与 OpenAI 和 skydive-cli 作者无隶属关系。
