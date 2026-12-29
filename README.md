# CSD

> Concept Story Development

**Every concept deserves a story. Every story deserves a mechanism.**

[v0.2.0-alpha](CHANGELOG.md) · [历史与方法](docs/README.md) · [工作流](workflows/README.md) · [仓库复核](docs/audit-v0.2.md)

---

## What is CSD?

CSD (Concept Story Development) is an open framework for transforming abstract concepts into emotionally engaging stories.

Our motto guides concept stories. CSD starts with what an audience can see and hear, so viewers can experience a mechanism through action and consequences. Misdirection and reversal are options. A relationship scene, an ad or a study of light can follow its own logic.

---

## Philosophy

- Story first, concept later.
- Audience cognition is the core of storytelling.
- For a concept story, choose a mechanism the audience can infer. Check dramatic interest separately.
- GitHub is the Single Source of Truth.

---

## CSD Director · 短片导演

[CSD Director](skills/csd-director/SKILL.md) turns a concept, script or reference frame into a story, shot plan or video prompt. Its Chinese-language guides cover [story](skills/csd-director/references/story.md), [direction](skills/csd-director/references/direction.md), [performance](skills/csd-director/references/acting.md) and [timing](skills/csd-director/references/timing.md).

Keep the entire [skill folder](skills/csd-director/) together. In a skill-enabled assistant, try this request once the skill is loaded.

> 用 $csd-director 把“负和博弈”拍成一条 30 秒的黑色幽默短片。让观众自己看出代价，给我一份完整的视频提示词。

**30 秒以内含 30 秒，默认一次生成。** 一份提示词里可以切镜或一镜到底，视觉风格自由。更长的片子先规划全片，再按自然转折分段。只改一处时保护其余已确认内容。只要提示词时不调用视频服务。

| 什么时候用 | 从这里进入 |
|---|---|
| 还没选定行为，或同一前提下两次修改仍失败 | [最小故事原型与前提检验](skills/csd-director/references/development.md) |
| 要知道观众读出了什么，或从不同角度找漏洞 | [独立观看与按需审查](skills/csd-director/references/review.md) |
| 多单元、多人声、参考图和局部改稿 | [排期](skills/csd-director/references/timing.md)与[衔接、锁定及修改范围](skills/csd-director/references/continuity.md) |
| 想知道新版或其中一步有没有帮助 | [版本对照与消融](skills/csd-director/references/evaluation.md)和[试跑题目](experiments/README.md) |

### 从仓库根目录试跑

Use Python 3 and the standard library. These commands run against files in this checkout.

```sh
python skills/csd-director/scripts/check_timing.py examples/survey.json
python skills/csd-director/scripts/prepare_viewing.py examples/viewing.json
python -m unittest discover -s tests
```

第一条检查[《都说方便》](skills/csd-director/references/examples.md)的时间轴。预期为一个单元，首尾问话相同会提醒一次，允许保留。第二条仅输出匿名观看材料，实际评审另做。两个脚本也支持 UTF-8 JSON 标准输入。排期通过不代表已经出片或观众一定看懂。

---

## Repository Structure

- [docs](docs/README.md) · Method history, scope and repository audit
- [experiments](experiments/README.md) · Comparisons, failed ideas and evidence limits
- [examples](examples/README.md) · Worked story and runnable inputs
- [templates](templates/README.md) · Copyable development and review forms
- [workflows](workflows/README.md) · How to select the next step
- [skills](skills/csd-director/) · Self-contained CSD Director package
- [tests](tests/) · Command-line and package regression tests

---

## Status

Active development. The [archived v0.1.0-alpha baseline](https://github.com/hlu907456-byte/CSD/tree/b68ba6c31ccdb00b3ce1aabc5c03853614274483) is also on [archive/v0.1.0-alpha](https://github.com/hlu907456-byte/CSD/tree/archive/v0.1.0-alpha). See the [change history](CHANGELOG.md) for the distinction between the repository version and historical method drafts.
