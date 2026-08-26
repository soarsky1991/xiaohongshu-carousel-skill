# v1.0.0 静态验证与脱敏 Release 流程

这是一套离线静态检查，不运行模型、不调用 runner、不创建远端、不登录或写入平台。它只验证当前公开源，按白名单构建两个可重复的本地 ZIP。

## 覆盖面

- 两个 Skill 的 Skill Creator 校验，以及 YAML frontmatter 只能有 `name` 和 `description`。
- 18 个预设的完整性，以及每项的风格 × 布局 × 配色三轴。
- Markdown 链接、MIT 许可证、20 张基础图库图片的 3:4 尺寸和清单 SHA-256。
- 7 张产品主题海报的原始 final、公开 WebP 和缩略图：相对路径、SHA-256、声明尺寸、实际 3:4 尺寸、字节数和 `READY_FOR_HUMAN_REVIEW` 状态；主图库总数固定为 20 + 7 = 27。
- README 的前五张图片必须依次引用首发 manifest 的五张公开 WebP，且合计小于 4 MiB；另外两张在完整 Gallery 展示，不要求 README 直接嵌入 20 张基础图。
- 四个逐字安装路径：`.agents/skills/xiaohongshu-carousel-cn/`、`~/.codex/skills/xiaohongshu-carousel-cn/`、`.claude/skills/xiaohongshu-carousel-cn/`、`.codebuddy/skills/xiaohongshu-carousel-cn/`。平台没有完整执行证据时，只能表述为“标准格式可安装”。
- 全公开树和 ZIP 快照的脱敏扫描；ZIP 只包含相应 Skill 目录内的 Markdown 文件，并在同一顶层目录附带一份根 MIT `LICENSE`，不包含私有 raw、绝对路径、运行审计或验证材料。
- 两个固定根目录的 ZIP 与 `SHA256SUMS` 的字节级重复构建；任何发布源目录中的符号链接都会直接失败。

## 首发图库 manifest 契约

首发图由视觉交付写入 `docs/gallery/launch/manifest.json`，并使用 `xiaohongshu-carousel-launch-manifest/1.0`。`assets` 必须恰有 7 项，并按首发图文顺序排列；README 精选其中前 5 项。每项都有唯一 `id`，以及 `final`、`public_webp`、`thumbnail` 三个对象；每个对象必须具备相对 `path`、64 位小写 `sha256`、`width`、`height`、`bytes` 和状态 `READY_FOR_HUMAN_REVIEW`。`public_webp.path` 必须以 `.webp` 结尾。三种文件均须实际存在、不是符号链接、与 manifest 的哈希/尺寸/字节数一致且为 3:4。

## 执行

从仓库根目录执行：

~~~sh
python3 scripts/validate_release.py --negative-tests
python3 scripts/validate_release.py --build --reproducibility --output "$(mktemp -d)"
~~~

第一条包含离线负测；第二条建立本地临时发布目录并与第二次独立构建逐字节比对。任何失败都不得把静态检查说成平台实测，也不得把 ZIP 作为已发布版本。

## 允许的发布内容

发布清单由 [release/release-allowlist.json](../../release/release-allowlist.json) 固定：

- `xiaohongshu-carousel-cn-v1.0.0.zip` 的根目录只能是 `xiaohongshu-carousel-cn/`，其中包含 Skill 源文件和 MIT `LICENSE`。
- `prompt-workflows-cn-v1.0.0.zip` 的根目录只能是 `prompt-workflows-cn/`，其中包含 Skill 源文件和 MIT `LICENSE`。

构建产物应放在仓库外的临时目录或交付目录，不能回写公开源树。私有夹具、原始输出、绝对本机路径、运行审计、授权卡和 Round 证据均不属于公开包。
