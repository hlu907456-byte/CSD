# 快速开始

## 先试一个小问题

在支持 Skill 的助手中保留完整的 [csd-director 目录](../skills/csd-director/)，按所用工具的方式载入。只复制入口会丢失参考资料和脚本。普通对话环境可用 [简版引导词](../prompt/system_prompt.md)。

> 用 $csd-director 把「负和博弈」放进一场父女间的小争执。给我两个短构思，指出双方为什么继续、共同少了什么。先别写台词。

先检查一件事。假如父亲损失两枚，女儿正好得到两枚，合计没有变化。只有可追踪的额外损耗才能支持这次选题。见 [父女分饼干](../examples/negative_sum_game.md)。

## 沿用已选的方案

> 保留刚才选中的规则和结尾，写 25 秒分镜。每一镜分开标动作、声源和原话。不要用旁白解释输赢。

> 按分镜改成一份可直接复制的 16:9 视频提示词。保留最后一拍的停顿，不输出分析。

需要诊断时，再用 [评审表](../templates/concept-review.md) 对照。已有定稿可以直接从第二步开始。只要修改一个镜头时，给出镜号、原文、不动的部分和希望改变的地方。

## 可选检查

从仓库根目录执行以下命令，使用 Python 3 标准库。

```sh
python skills/csd-director/scripts/check_timing.py examples/survey.json
python skills/csd-director/scripts/prepare_viewing.py examples/viewing.json --through 1
```

第一条使用[《都说方便》的时间轴](../examples/survey.json)。首尾问话有意重复，检查通过且给出一次提醒。把自己的画面与人声按[时间轴格式](../skills/csd-director/references/timing.md)填入新文件即可换稿。检查失败先看 `errors`，估算风险看 `warnings`。

第二条只展示[耳机与座位](../examples/viewing.json)第一段的画面和声音。先收一句自由复述，去掉 `--through 1` 再看全稿。不要把原始文件或预期答案一起发给读者。没有 Python 时可以按[观看步骤](../skills/csd-director/references/review.md)手工摘录。
