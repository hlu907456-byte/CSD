# Workflows

Development workflows used by CSD.

A workflow defines the process of transforming a concept into a story.

Prompts are only implementation details.

## 从用户的交付目标进入

| 用户要做的事 | 执行路径 | 停在哪里 |
|---|---|---|
| 把概念变成故事 | [筛选行为](../skills/csd-director/references/story.md) → 有待选问题才做[原型](../skills/csd-director/references/development.md) → 按可见证据组织选择和后果 | 只要故事就交故事 |
| 从既有剧本排镜 | 先锁定原话与顺序 → [安排视点](../skills/csd-director/references/direction.md) → 有人表演才选[动作](../skills/csd-director/references/acting.md) | 分镜含时码和声源，不接管剧作 |
| 生成提示词 | 确认时长、素材用途和可见变化 → [统一画声排期](../skills/csd-director/references/timing.md) → 核对每个单元 | 30 秒以内默认一份，镜头数自由。用户只要文字就不调用视频服务 |
| 修一处 | 对照[确认项与改动范围](../skills/csd-director/references/continuity.md) → 修指定处并复核邻接状态。若同一前提下两改仍失败，先检验前提 | 交受影响的单元，明确只要差异则只交差异 |
| 找遗漏或比较版本 | [独立观看与专项审查](../skills/csd-director/references/review.md) → 需要检验变化才做[对照与消融](../skills/csd-director/references/evaluation.md) | 区分实测、反例、未决与风格偏好 |

反复出现的可判定错误先查是否能由[已有字段](../skills/csd-director/references/continuity.md)表达。能稳定复现时留下错误输入，再补最小检查与正确例。重复台词等有合理例外的情况优先提醒。表达趣味、留白和风格留给具体作品判断。

## 从样片返回

1. 先把生成结果对回原提示词。提示词缺少那一拍，回到分镜。提示词写了、样片没表现出来，先查同一秒是否有互相争夺注意力的动作。
2. 样片表现清楚而读者归因不同，检查区分性证据。读者能讲清道理却对结尾无感，回到人物眼前的选择。
3. 锁定已经生效的部分，每轮只改变能区分原因的那一项。保留失败稿和下一次对照。

可用[概念评审表](../templates/concept-review.md)记录同一问题每轮的证据。对照[观众认知曲线](../docs/03_Audience_Cognitive_Curve.md)时，把预期和实际复述分别填写。
