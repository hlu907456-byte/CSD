# CSD

> Concept Story Development

**Every concept deserves a story. Every story deserves a mechanism.**

---

## What is CSD?

CSD (Concept Story Development) is an open framework for transforming abstract concepts into emotionally engaging stories.

Instead of explaining theories directly, CSD starts from audience cognition, builds narrative misdirection, and finally reveals the underlying mechanism.

The goal is not to teach concepts.

The goal is to make audiences *experience* them.

---

## Philosophy

- Story first, concept later.
- Audience cognition is the core of storytelling.
- Every story should reveal one mechanism.
- GitHub is the Single Source of Truth.

---

## CSD Director · 短片导演

[CSD Director](skills/csd-director/SKILL.md) turns a concept, script or reference frame into a shot plan and a video prompt. Its Chinese-language guides cover [story development](skills/csd-director/references/story.md), [performance](skills/csd-director/references/acting.md) and [timing](skills/csd-director/references/timing.md).

Keep the entire [skill folder](skills/csd-director/) together. In a skill-enabled assistant, try this request once the skill is loaded.

> 用 $csd-director 把“负和博弈”拍成一条 30 秒的黑色幽默短片。让观众自己看出代价，给我一份完整的视频提示词。

Clips of up to 30 seconds use one generation request by default. The prompt can include cuts or a continuous take. For longer films, plan the whole story first and split at natural transitions. See [three example prompts](skills/csd-director/references/examples.md).

The optional timing checker uses the Python standard library. From the repository root, run the following commands with a timeline in the [documented JSON format](skills/csd-director/references/timing.md).

```sh
python skills/csd-director/scripts/check_timing.py timeline.json
python -m unittest discover -s tests
```

---

## Repository Structure

```
docs/           Methodology and specifications
experiments/    Failed ideas and development history
examples/       Complete story examples
templates/      Reusable review templates
workflows/      Creative workflows
skills/         Reusable assistant skills
tests/          Regression tests
```

---

## Status

Current Version

```
v0.1.0-alpha
```

🚧 Under Active Development
