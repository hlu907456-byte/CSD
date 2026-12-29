# CSD 方法与历史

当前仓库版本见[首页](../README.md)和[变更记录](../CHANGELOG.md)。本目录索引方法沿革。实际创作从 [CSD Director](../skills/csd-director/SKILL.md) 进入，按用户当前明确要求、参考素材锁定项和技能默认值的顺序处理。只有技能目录也能独立运行，不依赖历史草稿或聊天记录。

## 如何读旧稿

| 保留原路径的材料 | 可以继续使用的部分 | 应用边界 |
|---|---|---|
| [Core Principles 05 与 06](docs/01_Core_Principles.md) | 让关键事件独立成立，留给观众最后一步推断 | 文件只含 05、06。三层结构适用于重估前情的任务。90% / 10% 是写作比喻，不能当作验收比例 |
| [Behavior Filters V0.5-alpha](behavior_filters.md) | 频率、可视性、自主性、延迟、环境变量、机制可见性、简洁性 | 文档自己的草稿号。星级与多数票不是作品评分，延迟和环境变化的部分判断来自特定种花案例 |
| [Subject Agency 单项笔记](04_Behavior_Discovery.md) | 解释为何环境题材中低自主性对象可减少干扰 | 与七项筛选的第 3 项重叠。博弈或关系中的自主选择恰好可能是戏眼 |
| [旧版首页副本](../AEADME.md) | 查看早期结构设想及原始口号 | 旧稿保留转义字符，曾列出的 `prompts/` 当时未落地。当前资源见首页 |

当前的适用条件和示例见[内容与观众认知](../skills/csd-director/references/story.md)、[原型与前提](../skills/csd-director/references/development.md)和[工作流](../workflows/README.md)。没有补写缺失编号的原则，历史文件和原目录均保留。

## 版本定位

[仓库复核与来源对照](audit-v0.2.md)列出旧版证据、复现条件、修复和验证边界。

[v0.1.0-alpha 的固定快照](https://github.com/hlu907456-byte/CSD/tree/b68ba6c31ccdb00b3ce1aabc5c03853614274483)含原版 Director 和 20 项测试。要并排复查，在仓库根目录执行 `git worktree add --detach ../CSD-v0.1.0-alpha b68ba6c31ccdb00b3ce1aabc5c03853614274483`，目标目录应未被占用。这样不会切换当前工作目录。
