# 小红书图文助手

![提示词库不是句子堆](docs/gallery/case-lab/03-editorial-cover.webp)

小红书图文助手（技术标识：`xiaohongshu-carousel-cn`）不是图片生成器，而是一套中文图文创作工作流：先定义读者要保存、填写或判断的对象，再组织连续故事、视觉 brief、原创提示词与人工上传清单。它帮助创作者把真实经验和方法写得更具体、更有启发，也更容易被读者带走。

适合希望把“小红书图文”从几张装饰卡，变成读者可带走的工作表、检查单、决策规则或学习路线的创作者与产品团队。

## 它和图片提示词模板有什么不同

| 只从画面开始 | 本 Skill 的规格层 |
| --- | --- |
| 先选审美，再补内容 | 先定义读者的行动对象，再选叙事与视觉 |
| 一张张独立生成 | 连续故事板、跨页锚点与上传顺序 |
| 让图片替内容说话 | 让图片服务于工作表、清单、比较或判断对象 |
| 只给正向提示词 | 同时给负向约束与发布前检查 |
| 生成后直接交平台 | 只交到人工上传前的检查清单 |

## 安装：60 秒开始

本仓库的公开 Skill 目录只有 `SKILL.md` 与 `references/`，不含平台专属分支、账号配置、脚本或发布能力。完整复制目录后，在新任务中点名 `$xiaohongshu-carousel-cn` 即可开始。

| 平台 | 精确目标位置 | 发现检查 | 安装说明 |
| --- | --- | --- | --- |
| Codex（项目级） | `<项目根>/.agents/skills/xiaohongshu-carousel-cn/` | 确认该目录内有 `SKILL.md` 与 `references/`，在新任务中点名该 Skill。 | 标准 Markdown 格式。 |
| Codex（用户级） | `~/.codex/skills/xiaohongshu-carousel-cn/` | 重启/新开 Codex 任务后点名该 Skill；若未发现，检查目录名与 frontmatter。 | 标准 Markdown 格式。 |
| Claude Code（项目级） | `<项目根>/.claude/skills/xiaohongshu-carousel-cn/` | 新开任务，点名该 Skill；发现失败时检查整个目录是否复制完整。 | 标准 Markdown 格式。 |
| Claude Code（用户级） | `~/.claude/skills/xiaohongshu-carousel-cn/` | 新开任务，点名该 Skill；发现失败时检查整个目录是否被完整复制。 | 标准 Markdown 格式。 |
| WorkBuddy / CodeBuddy CLI（项目级） | `<项目根>/.codebuddy/skills/xiaohongshu-carousel-cn/` | 完整复制目录后新开任务，点名该 Skill；若未发现，检查目录名、frontmatter 与 `references/` 是否完整。 | 标准 Markdown 格式。 |

通用手工安装：完整复制 `xiaohongshu-carousel-cn/`，保留相对 `references/` 结构；不要只复制 `SKILL.md`，不要把根 README、图库、案例或测试材料放入 Skill 目录。

## 可复核公开演示：24 张提示词卡怎样连成 12 条工作流

这个演示把本仓库已经完成的 [24 张提示词卡](prompt-workflows-cn/references/prompt-cards.md)、[12 条工作流](prompt-workflows-cn/references/workflow-library.md) 和第 5 张 image-2 海报，直接组织成一套七页创作包。

### 输入

```text
主题：24 张提示词卡怎样连成 12 条工作流
读者：希望把零散提示词做成可复用系统的 AI 工具创作者
目的：让读者理解“卡片是单元，工作流是连接”
可用材料：本仓库 prompt-cards.md、workflow-library.md
素材限制：只展示公开仓库工件；不出现人物、客户、界面或效果数字
页数：7
```

### 路由

| 选择 | 组合 | 为什么这样选 | 不适用时机 |
| --- | --- | --- | --- |
| 主选：`02 工具工作流` | 工程蓝图 × 路线 × 钴蓝留白 | 核心是把独立卡片连接成有起点、门槛和停止条件的路线。 | 只解释一个抽象概念、不需要行动路径时会显得过重。 |
| 备选：`14 抽象概念` | 立体物件演示 × 单焦点 × 钴蓝留白 | 适合只解释“卡片与工作流”的关系。 | 需要展示 12 条真实工作流结构时信息容量不足。 |

### 标题与封面钩子

| 标题候选 | 可见字符数 | 封面钩子 | 判断 |
| --- | ---: | --- | --- |
| 24张提示词卡怎么用 | 10 | 卡片不是收藏品 | 读者问题最直接。 |
| 提示词库不该只堆句子 | 10 | 从单句到工作流 | 判断张力最强。 |
| 把24张卡连成12条工作流 | 13 | 每一步都有门槛 | **选定**：准确对应仓库工件，内页可以完整兑现。 |

### 七页故事板

| 页 | 中心对象 | 读者带走什么 |
| ---: | --- | --- |
| 1 | 散落卡片与一条未连接的路径 | 看到“提示词很多”不等于“任务能走完”。 |
| 2 | 五字段提示词卡 | 认识任务、输入、判断、输出、检查这五个固定字段。 |
| 3 | 卡片与工作流的连接关系 | 明白卡片解决一步，工作流负责顺序、门槛和停止。 |
| 4 | 选流规则 | 先从要交付的结果选工作流，再选择主卡与复核卡。 |
| 5 | 仓库真实工作流 `09 Skill 产品化` | 看见从规格、方法、案例、README 到兼容性测试和交接的真实链路。 |
| 6 | 适用边界 | 不把平台专属动作、账号能力或自动发布塞进标准 Skill。 |
| 7 | 可保存清单 | 用“结果—材料—规则—产物—检查—停止”搭自己的工作流。 |

完整创作包还会继续给出正文、逐页 visual brief、正负提示词、评论区问题和人工上传清单；这里截取的是 README 最容易核对的部分。

## 从主题到创作包

使用时给出主题、读者、目的、可公开的真实经验或材料、品牌约束、页数和素材限制。Skill 会先选择预设与三轴视觉，再交付标题、故事板、逐页提示词、正文和人工上传清单。

普通经验、方法、观点、工作流和模板直接讲启发与行动，不附来源标签、脚注或独立说明。只有直接引用、精确高风险数字或医疗、金融、法律等内容确实需要归属时，才在相关句子里自然简短说明。

没有获准公开的真实填写材料时，可保存对象默认是空白可复用的表、清单、量规、路线或决策规则；人物、现实情境、填写内容和结果不会被凭空补入。

完整交付结构见 [输出模板](xiaohongshu-carousel-cn/references/output-template.md)，主题路由见 [21 个预设](xiaohongshu-carousel-cn/references/preset-router.md)。

## 能力

| 能力 | 交付内容 | 约束 |
| --- | --- | --- |
| 选题路由 | 21 个预设，给主选、备选与不适用条件 | 风格、布局、配色必须来自固定词表；先服从事实与版权边界。 |
| 连续叙事 | 默认 7 页，支持合理的 3–10 页调整 | 每页有一个教学对象，不添加空泛装饰页。 |
| 三轴视觉 | 15 种风格 × 8 种布局 × 8 套配色 | 三层独立选择；机械校验检查所有 21 个预设。 |
| 创作包 | 标题、正文、故事板、visual brief、正负提示词、质检、人工清单 | 图片不承担长文本、精确数据或真实证据。 |
| 安全门禁 | 事实、版权、隐私、承诺、平台图文质量 | 未闭环时只能 `BLOCKED_DO_NOT_PUBLISH`。 |

完整词表与路由见 [场景预设](xiaohongshu-carousel-cn/references/preset-router.md)、[视觉风格](xiaohongshu-carousel-cn/references/visual-style-library.md)、[布局](xiaohongshu-carousel-cn/references/layout-library.md) 和 [配色](xiaohongshu-carousel-cn/references/palette-library.md)。

## 真实仓库产物

这里没有虚构的客户、经验或职场故事。以下三项都能在本仓库直接打开核对：

| 产物案例 | 说明 | 记录 |
| --- | --- | --- |
| 小红书图文助手 | 21 个预设与三轴视觉系统如何组成创作规格。 | [查看](docs/cases/real-productization.md) |
| 提示词工作台 | 24 张原创提示词卡与 12 条工作流如何成为可复用工件。 | [查看](docs/cases/prompt-workflows-productization.md) |
| 图库 QA | 基础视觉与产品海报如何留下可检查的生成和审查记录。 | [查看](docs/cases/gallery-qa-productization.md) |

这些记录只说明公开文件中可以观察到的工件，不声称平台审核、外部安装、发布、流量、客户或商业结果。

## Gallery

图库目前有 33 张原创生成视觉：27 张已经进入 v1 基线（20 张风格与布局预览、7 张产品主题海报），另有 6 张多视觉、高密度案例进入[案例暂存区](docs/gallery/case-lab/README.md)。暂存区通过审查不等于自动替换主 Gallery；只有中文、内容对象、移动端可读性和提示词记录持续稳定时才升级。

### 案例暂存区：不再只有黄皮纸

三套新路线分别使用青春阳光编辑部、活力数字杂志和数据工具图谱。内页不交空板，而是填入本仓库真实存在的词条、产品结构与改版决定。

| 活力数字杂志：真实工作流 | 青春阳光：行动题封面 |
| --- | --- |
| ![真实 Skill 产品化工作流](docs/gallery/case-lab/04-editorial-workflow.webp) | ![把模糊问题写成行动题](docs/gallery/case-lab/01-youth-cover.webp) |

| 青春阳光：已填写行动题 | 数据工具图谱：本项目决策卡 |
| --- | --- |
| ![让图文可保存的已填写行动题](docs/gallery/case-lab/02-youth-worksheet.webp) | ![本项目的一张决策卡](docs/gallery/case-lab/06-data-decision-card.webp) |

查看 [案例暂存区六图](docs/gallery/case-lab/README.md)、[Canva 可编辑复刻规格](docs/gallery/case-lab/canva-layout-spec.md)、[逐页提示词](docs/gallery/case-lab/prompts/README.md) 与[六图审查](docs/gallery/case-lab/audit.md)。原来的 27 张基线视觉仍保留在[完整 Gallery](docs/gallery/README.md)、[首发系列](docs/gallery/launch/README.md)、[生成记录](docs/gallery/prompts/manifest.md)和[资产审查](docs/gallery/asset-audit.md)中。

## 原创方法

本项目研究过 13 个公开项目，并在 [上游方法与许可矩阵](prompt-workflows-cn/references/upstream-methods.md) 中记录许可证与取舍。公开 Skill、24 张提示词卡、12 条工作流、案例文案和 7 张首发视觉均使用本项目的新表达，不复制第三方提示词、案例、参数或品牌风格。普通自媒体成品不会把这套研究记录搬到读者正文里。

## 测试与安全

- 当前验证状态：2026-08-27 的隔离 smoke 中，Codex 已实际发现本 Skill，并用 T01 生成完整中文七页创作包；这是单次兼容性 smoke，不是双委员会连续两轮结论，因此仍不写“已支持”。Claude Code 的 T01/T05/T11 在读取 Skill 前因本机 OAuth 失效终止；WorkBuddy 尚未完成新基线正式验证。
- [压力测试与冻结状态](docs/testing/stress-test.md) 区分静态检查、单轮账本与正式兼容性结论；本轮不以静态检查或安装说明冒充正式验证。
- [双委员会协议](docs/testing/double-committee-protocol.md) 规定隔离、夹具、断言、评分、基线锁和连续通过门槛。
- `tests/check_product_surface.py` 只做公开表面静态检查：YAML 前言、链接、词表、脱敏、案例声明与安装说明；最多运行三轮，不调用模型、不做外部写入，也不构成平台验证。
- 后台门禁：不读取凭据、账号或私有路径；不登录、不抓取、不互动、不上传、不发布。决定性材料不足时先补充信息或阻断，不把内部核查语言变成读者正文。

## 路线图

1. 在新冻结基线上完成受控的跨平台兼容性复测，并只将有可追溯证据的结论写入公开状态。
2. **进行中：** 7 张首发海报继续作为 v1 基线；6 张多视觉、高密度案例已经进入[案例暂存区](docs/gallery/case-lab/README.md)，通过持续复核后再决定是否提升为正式 Gallery。
3. 只有有公开聚合材料的真实运行，才补充相应的产品状态。
4. 达到协议规定的连续通过门槛后，再由用户单独决定是否进行任何外部发布动作。

## 贡献与版本

请先阅读 [贡献说明](CONTRIBUTING.md)、[安全政策](SECURITY.md) 与 [变更记录](CHANGELOG.md)。提交应保持 Skill 目录仅含 `SKILL.md` 与 `references/`，不得加入凭据、账号、私有路径、原始模型输出或平台专属自动化。

当前工作版本：`v1.0.0`。许可证：[MIT](LICENSE)。

## prompt-workflows-cn

`prompt-workflows-cn` 是独立可安装的纯 Markdown 工作台，用中文将模糊任务设计为可复用、可检查的提示词与多步骤工作流。它服务研究、内容、产品、工程、数据、审查与人工交接；不属于 `xiaohongshu-carousel-cn/` 的上传目录。

- [24 张原创提示词卡](prompt-workflows-cn/references/prompt-cards.md)
- [12 条原创工作流](prompt-workflows-cn/references/workflow-library.md)
- [质量与评估](prompt-workflows-cn/references/quality-and-evaluation.md)
- [上游方法与许可矩阵](prompt-workflows-cn/references/upstream-methods.md)

最小尝试：`用 $prompt-workflows-cn 把“整理用户反馈后决定下一版功能”设计成可复用工作流；已有材料是三份匿名反馈；没有可靠量化数据；输出要含证据账本、决策量规、验收标准和人工交接。`
