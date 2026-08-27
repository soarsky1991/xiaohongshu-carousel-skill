# 上游方法研究与许可矩阵

核验日期：2026-08-20。以下是对公开 GitHub 仓库当前默认分支与仓库许可证元数据的只读核验。此表只记录可独立表述的方法抽象；本项目不复制上游提示词、案例、图片、参数、专属命令、工作流命名或品牌表达。`未声明` 不等于可自由复用：这类项目仅作登记和风险边界，不迁移受保护内容。

| 来源 / 当前状态 | 许可证 | 可迁移抽象 | 本项目的原创实现 | 明确排除项 |
| --- | --- | --- | --- | --- |
| [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills)（`main@6b7a2e417500`） | MIT | 将内容任务拆为可选择的视觉维度与信息密度，并先让使用者选择任务对象。 | 本项目重新设计为 15 风格、8 布局、8 配色的独立词表；21 项路由只以读者任务、内容对象与边界选择。 | 上游 Skill 正文、命令、预设名、样例、图片、参数、发布与凭据路线。 |
| [openai/skills](https://github.com/openai/skills)（`main@49f948faa925`；README 标明已弃用） | 根仓库未声明；该仓库说明单个 Skill 可能各有 LICENSE.txt。 | 把简短入口与按需读取的参考资料分层，避免把全部细节塞进单一指令。 | 两个 Skill 只用 `SKILL.md` 与 `references/`；入口只负责路由、约束和引用。 | 任一上游 Skill 文本、插件配置、安装器实现、样例资源与个别许可证未核验内容。 |
| [openai/plugins](https://github.com/openai/plugins)（`main@11c74d6ba24d`） | 根仓库未声明。 | Skill 可作为更大插件的可选表面，行为契约应与分发外壳分离。 | 保持本项目为纯 Markdown 规格层；不要求插件、MCP、应用或外部工具。 | manifest、插件样例、市场配置、任何工具连接与平台专属行为。 |
| [anthropics/skills](https://github.com/anthropics/skills)（`main@0a64e398ec6b`） | 根仓库未声明；README 说明部分样例资源为 Apache-2.0、部分仅 source-available。 | 每个 Skill 自包含，元数据描述适用任务；在采用前先确认每个单元许可证。 | 以 `name`、`description` 与独立 Markdown 引用构成平台中立的最小包。 | 各 Skill 的正文、文档处理实现、插件命令和许可证不明确的内容。 |
| [github/awesome-copilot](https://github.com/github/awesome-copilot)（`main@318066d2213b`） | MIT | 任务说明需要清楚的背景、限制与可核验输出，社区配置应保留安全审查。 | 最小输入表、输出契约和对抗审查卡均以中文重新编写。 | Copilot 指令文件、agent 配置、社区提示词、案例与品牌格式。 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo)（`main@98b90a3d046a`） | MIT | 提示词可用夹具、断言与独立评分来检查，而非只凭一次好看的回答。 | 12 个通用压力夹具、五类断言、0–2 评分表与失败停止规则。 | YAML/CLI 配置、红队 payload、provider 参数、扫描规则、原始输出与密钥路线。 |
| [NirDiamant/Prompt_Engineering](https://github.com/NirDiamant/Prompt_Engineering)（`main@1d28822e826a`） | 自定义协议：仅非商业使用，需署名；商业权利保留。 | 仅登记“从基础到高级的提示工程练习”这一研究范围，不迁移其内容。 | 本库的卡片、工作流与测试字段均独立中文撰写，未以该库材料作为实现输入。 | 所有 notebook、教程文字、提示词、案例、链式推理、代码与练习结构。 |
| [JuliusBrussee/the-prompt-library](https://github.com/JuliusBrussee/the-prompt-library)（`main@d0f320b061c7`） | MIT | 把提示词视为可组织、可复核的工件，并让输入变量与输出格式可见。 | 五段式：任务、输入、判断规则、输出契约、交付前检查；卡与工作流分离。 | 任何 production-ready prompt、MCP 接入、目录结构、变量写法与样例资源。 |
| [Comfy-Org/comfy-claude-prompt-library](https://github.com/Comfy-Org/comfy-claude-prompt-library)（`master@c1df67357992`） | MIT | 将重复性任务按职责收束为小而明确的操作单元，并保留过程记录。 | 24 张跨项目卡与 12 条有停止条件的中文工作流。 | Claude Code 命令、memory、专属格式、提示词正文、案例和配置。 |
| [chr15m/runprompt](https://github.com/chr15m/runprompt)（`main@8e752b62adcc`） | MIT | 提示词应有版本化输入、结构化输出与可重复的质量检查。 | Markdown 卡片中的变量、验收清单和公开的无敏感测试说明。 | CLI、供应商接入、shell 命令、配置语法、参数、认证与模型调用。 |
| [autoclaw-cc/xiaohongshu-skills](https://github.com/autoclaw-cc/xiaohongshu-skills)（`main@b043748282a5`） | MIT | 只登记“小红书创作任务需要叙事与视觉结构”的问题空间。 | 本项目独立定义可保存对象、七页故事板、三轴视觉词表和人工上传清单。 | 上游小红书 Skill、提示词、预设、案例、图片、自动化、账号与发布路径。 |
| [jackwener/xiaohongshu-cli](https://github.com/jackwener/xiaohongshu-cli)（`main@4d63f3c0c85c`） | 未声明（GitHub 元数据为 NOASSERTION）。 | 无；它提醒本项目把“创作规格”与平台 API/互动能力严格隔离。 | 明确不登录、不抓取、不互动、不上传、不发布；输出止于人工清单。 | 逆向 API、搜索/读取/互动命令、会话、Cookie、账号动作、实现与任何内容样例。 |
| [Xiangyu-CAS/xiaohongshu-ops-skill](https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill)（`main@5b0b80b72613`） | 未声明（GitHub 元数据为 NOASSERTION）。 | 无；它提醒本项目不把运营托管或复刻纳入创作交付。 | 只输出本地创作包、证据边界和上传前人工复核。 | 托管、复刻、分析、账号、互动、自动发布、提示词、案例与品牌表达。 |

## 采用顺序

1. 先用本项目的五段式卡与停止条件固定输入、事实和不执行动作。
2. 需要研究来源时，先完成许可证与证据矩阵；许可不清只登记、不迁移。
3. 需要验证时，使用夹具、断言、隔离和独立评分的抽象，不导入第三方配置或原始输出。
4. 小红书相关上游只用于识别必须排除的平台动作；本项目始终止于人工上传前的本地材料。

## 核验范围

每一项均链接到其公开 GitHub 仓库。许可证状态来自 2026-08-20 的 GitHub 仓库元数据；NirDiamant 项另外读取了仓库 `LICENSE` 的自定义非商业条款。许可证或内容状态若变化，重新核验后再决定是否采用新的抽象。
