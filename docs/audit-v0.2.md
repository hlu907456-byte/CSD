# CSD v0.2.0-alpha 仓库复核

基线是 [b68ba6c](https://github.com/hlu907456-byte/CSD/tree/b68ba6c31ccdb00b3ce1aabc5c03853614274483)，共 22 个受跟踪文件。复核了全部文件、14 个既有提交的路径变化、分支、标签和入口。开始时 `main` 和 `archive/v0.1.0-alpha` 指向同一提交，未发现其他分支、标签或打开的 PR。保留该归档与历史原件。版本记录见[变更日志](../CHANGELOG.md)。

## 已复现的问题与处理

下表左列的 GitHub 链接固定到旧版。严重度按是否会默默改变交付、误放行、阻断检查或误导使用排列。

| 优先级与旧版证据 | 现象与影响 | 当前处理 |
|---|---|---|
| 高 · [check_timing.py 117–123](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/scripts/check_timing.py#L117-L123) | 同一条语音先写 `"who":"甲"` 再写 `"who":"乙"`，命令返回成功，只剩乙。重复的时间轴字段也会被后值覆盖 | [输入解析](../skills/csd-director/scripts/check_timing.py)逐层拒绝重复键。[命令行测试](../tests/test_timing_cli.py)同时覆盖顶层和嵌套字段 |
| 中 · [check_timing.py 25–44](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/scripts/check_timing.py#L25-L44)、[71–77](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/scripts/check_timing.py#L71-L77) | 固定容差让 `{"duration":0.0000001}` 缺画面仍通过。30.0000005 秒没有分段也通过。这是极小边界上的误放行 | 连续轨不能为空，总长大于 30 秒必须有多个单元。吸收浮点舍入误差，保留恰好 30 秒一次请求 |
| 中 · [check_timing.py 87–98](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/scripts/check_timing.py#L87-L98)、[119–123](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/scripts/check_timing.py#L119-L123) | 说话人含孤立 Unicode 代理码时输出崩溃，原话同样异常时实测时长分支可漏检。1 秒窗口放入 1.0004 秒语音会报「还需 0.000s」 | 拒绝异常文本，数据出错返回 JSON 和非零退出码，短缺不再显示成零 |
| 中 · [入口 21–24](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/SKILL.md#L21-L24)、[direction.md 26–30](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/references/direction.md#L26-L30) | 入口只锁参考指定项，细则却先锁多人图的位置、人数和朝向。按字面执行会限制纯风格参考 | [按图的用途区分首帧与风格](../skills/csd-director/references/direction.md)，用[范围检查](../skills/csd-director/references/continuity.md)核对明确锁定项 |
| 中 · [旧 README 13–26](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/README.md#L13-L26)、[docs 3–9](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/docs/README.md#L3-L9)、[原则 163–165](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/docs/docs/01_Core_Principles.md#L163-L165) | 旧首页泛化误导与揭示，历史目录又自称唯一权威，可能把星级、90/10 比例或三层反转误用到关系戏、广告和纯视觉 | 入口原本就允许其他结构。[方法索引](README.md)明确旧稿的用途，首页说明口号范围，原稿保留 |
| 低 · [旧使用命令 40–45](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/README.md#L40-L45)、[测试目录](https://github.com/hlu907456-byte/CSD/tree/b68ba6c31ccdb00b3ce1aabc5c03853614274483/tests) | 旧版规定的 `-s tests` 跑通 20 项。直接从根目录发现则为 0 项。文档要求自行准备 `timeline.json`，新检出不能原样运行该行 | 提供[可执行输入](../examples/README.md)、根目录发现入口和[整包回归](../tests/test_repository.py) |
| 低 · [旧首页 63–71](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/README.md#L63-L71)、[变更日志 3–11](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/CHANGELOG.md#L3-L11)、[筛选稿 1–3](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/docs/behavior_filters.md#L1-L3)、[旧副本 59–74](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/AEADME.md#L59-L74) | 首页 v0.1.0-alpha、Director 未发布条目和方法稿 V0.5-alpha 口径不同。旧副本列出不存在的 prompts 目录。模板、示例、实验、工作流四个入口只有说明 | 区分仓库版本与草稿号，保留旧路径并补充可用内容。旧版表演指南提到的[原库附录](https://github.com/hlu907456-byte/CSD/blob/b68ba6c31ccdb00b3ce1aabc5c03853614274483/skills/csd-director/references/acting.md#L1-L4)不在仓库内，改为直接链接现有取材库 |

## 六项机制的来源和落点

核对 [Cursor pstack 0.15.51](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/.cursor-plugin/plugin.json#L1-L5) 的固定源码快照 `af458a9`。以下是面向短片的适配，运行不依赖 Cursor、pstack、特定模型或外部服务。

| 源码 | 从工程流程保留的机制 | CSD 入口 |
|---|---|---|
| [Attack the Premise](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-attack-the-premise/SKILL.md#L9-L15) | 同一前提下多次未通过同一检查，先找到能反驳前提的观察 | [两改失效后暂停润色](../skills/csd-director/references/development.md) |
| [Prototype](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/prototype.md#L5-L12) | 有选择才做低成本原型，比较不同方案的实际表现 | [六项事件与两条判断轴](../skills/csd-director/references/development.md) |
| [Eval 的盲法](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/eval.md#L5-L13) | 隔离任务和评判信息，隐藏候选身份。盲法是此流程中的步骤 | [画声材料与六个观看问题](../skills/csd-director/references/review.md)，[材料脚本](../skills/csd-director/scripts/prepare_viewing.py) |
| [Encode Lessons in Structure](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-encode-lessons-in-structure/SKILL.md#L1-L11) | 能稳定判断的重复错误交给结构或测试，审美问题保留判断空间 | [声源、生成边界与重复提示](../skills/csd-director/references/timing.md)，[状态和改动范围](../skills/csd-director/references/continuity.md) |
| [Interrogate](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/interrogate/SKILL.md#L15-L25) | 独立找反例，复核证据再合并。原流程要求运行证明，短片则区分事实、竞争解释和偏好 | [按需选取六类审查视角](../skills/csd-director/references/review.md) |
| [Eval](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/eval.md#L15-L25) | 固定条件、保留对照、单项消融、负对照和失败样本 | [评估协议](../skills/csd-director/references/evaluation.md)及[实际试跑](../experiments/README.md) |

## 验证范围

- 用 Python 3.12.16 和 3.13.5 从根目录运行 `python -m unittest discover -s tests`，两次均通过 54 项。Python 3.12 下直接运行 `python -m unittest discover` 也发现并通过 54 项。按索引中的命令另检出原始工作树，旧版 20 项测试在旧版和新脚本上均通过。
- 用例覆盖文件和标准输入、异常输入、文档内 JSON、两条首页命令、局部改动与生成边界、目录外独立运行。另用整数时间格对照 2,000 组固定种子的静默区间。一次性探查还变异了 6,000 组 JSON 字段，检查返回值或捕获的错误能否编码为 JSON，不据此推断所有输入都已覆盖。
- 逐字节核对旧首页副本、三份历史方法原稿、许可证、原三份提示词与表演取材库，均与基线相同。表演编号 01–50 连续。核查技能元数据、目录内链接可达性，以及独立副本中的真实文字请求。
- [三组试跑](../experiments/first-pass.md)各一次，只有独立 AI 对文字预演的复述。其他五题只做新版入口检查。三组题材趋同，不能得出多样性或作品质量提升的结论。
- 结构检查只比较填入的值，不识别图像、真实口型、语义泄题或镜头可拍性。自定义拆分按[时长指南](../skills/csd-director/references/timing.md)另核。未进行真人放映、真实视频生成、外部平台能力或费用测试。
