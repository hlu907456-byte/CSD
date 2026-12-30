# CSD 方法与历史

当前仓库版本见[首页](../README.md)和[变更记录](../CHANGELOG.md)。本目录索引方法沿革。实际创作从 [CSD Director](../skills/csd-director/SKILL.md) 进入，按用户当前明确要求、参考素材锁定项和技能默认值的顺序处理。只有技能目录也能独立运行，不依赖历史草稿或聊天记录。

## 从哪里开始

| 你手上的问题 | 当前用法 |
|---|---|
| 第一次接触 CSD，想先跑通一次 | [快速开始](00_Quick_Start.md)与[对话引导词](../prompt/system_prompt.md) |
| 有概念，还没有可拍的行为 | [创作原则](01_Core_Principles.md) → [选择行为](selecting-actions.md) → [概念评审](02_Concept_Review.md) |
| 剧本写好了，想知道哪里让人误解 | [观众认知曲线](03_Audience_Cognitive_Curve.md)与[评审表](../templates/concept-review.md) |
| 想查方法的来历或改动依据 | [六项做法和首次复核](audit-v0.2.md)与[后续复核](audit-v0.2.1.md) |

## 如何读旧稿

| 保留原路径的材料 | 可以继续使用的部分 | 应用边界 |
|---|---|---|
| [Core Principles 05 与 06](docs/01_Core_Principles.md) | 让关键事件独立成立，留给观众最后一步推断 | 文件只含 05、06。三层结构适用于重估前情的任务。90% / 10% 是写作比喻，不能当作验收比例 |
| [Behavior Filters V0.5-alpha](behavior_filters.md) | 频率、可视性、自主性、延迟、环境变量、机制可见性、简洁性 | 文档自己的草稿号。星级与多数票不是作品评分，延迟和环境变化的部分判断来自特定种花案例 |
| [Subject Agency 单项笔记](04_Behavior_Discovery.md) | 解释为何环境题材中低自主性对象可减少干扰 | 与七项筛选的第 3 项重叠。博弈或关系中的自主选择恰好可能是戏眼 |
| [旧版首页副本](../AEADME.md) | 查看早期结构设想及原始口号 | 旧稿保留转义字符，曾列出的 `prompts/` 当时未落地。当前资源见首页 |

当前的适用条件和示例见[内容与观众认知](../skills/csd-director/references/story.md)、[原型与前提](../skills/csd-director/references/development.md)和[工作流](../workflows/README.md)。历史原件只收录 05、06，保留在原目录。当前指南的 01–04 是 v0.2.1-alpha 新增的工作原则。

## 版本定位

[v0.2.0-alpha 的固定快照](https://github.com/hlu907456-byte/CSD/tree/5dfc63c04f9028ef64b687cdf86efe9bada6f1ea)保留首次复核、六项做法和当时的 54 项测试。可以用同样的方式检出该提交，另选目标目录。

[v0.1.0-alpha 的固定快照](https://github.com/hlu907456-byte/CSD/tree/b68ba6c31ccdb00b3ce1aabc5c03853614274483)含原版 Director 和 20 项测试。要并排复查，在仓库根目录执行 `git worktree add --detach ../CSD-v0.1.0-alpha b68ba6c31ccdb00b3ce1aabc5c03853614274483`，目标目录应未被占用。这样不会切换当前工作目录。
