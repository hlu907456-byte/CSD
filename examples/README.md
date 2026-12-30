# Examples

Complete story examples developed using the CSD framework.

Each example should be reproducible from concept to final narrative.

## 两个概念怎样落到动作上

这两篇是新写的教学案例。复核时先看画面和声音，把「作者复核」留到读完再看。

- [《一人赢一次》](negative_sum_game.md) · 父女猜拳分饼干。两人各赢一次，为什么每人都少了两块？用券数区分转移与损耗。
- [《下一格》](learned_helplessness.md) · 新家两格花槽都有水。为什么还要拍空着的第二格？用同一按钮前后的结果区分环境变化与个人能力。

## 从问题到成品 · 《都说方便》

**目标**　让人发现调查只接触得到已经上楼的访客。片中不用说出概念。

1. 对比[门口调查与厨房回收](../skills/csd-director/references/development.md)。调查发生在入口上方，直接影响谁有机会回答。刮净碗里的剩菜则会扭曲观察值。保留前者。
2. 从开门和两次回答开始，先听见轮子撞响，随后才看见台阶。调查员看见推车人、迈出半步，最终仍向刚上楼的人提问。在新访客回答前切断。完整稿见[三种成品](../skills/csd-director/references/examples.md)的第一例。
3. 从仓库根目录运行 `python skills/csd-director/scripts/check_timing.py examples/survey.json`。[排期](survey.json)的四段画面对应四镜。12–25 秒全景有两个节拍，20 秒处没有切镜。30 秒共一个生成单元。首尾重复原话是有意的，校验提示可保留。
4. 独立观看时按[画声整理步骤](../skills/csd-director/references/review.md)摘出本片可见可闻的内容，先请读者自由复述。推车者也可能临时改变主意。即使如此，「她没被问到」依然成立。此处是创作判断，未收集观众反馈。

## 其他形式

- [同一镜头里的关系变化与无人物产品镜头](../skills/csd-director/references/examples.md)展示了另外两种观看顺序。
- [耳机与座位](viewing.json)是独立的文字预演样例。在根目录运行 `python skills/csd-director/scripts/prepare_viewing.py examples/viewing.json`。观看者可自行解释两人的关系。
- [负和博弈试跑](../experiments/first-pass.md)保留三份完整提示词和独立 AI 复述。它在技能目录外，不作为默认创作范本。
