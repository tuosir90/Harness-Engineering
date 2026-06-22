# harness-project-development-claude

一个面向 **Claude Code** 的 agent skill 包（Codex 版见同仓库的 `harness-project-development`）。它用 Harness Engineering 的方式，把业务需求先转成可执行、可验证的项目约束，再写入 Claude Code 会自动读取的 `CLAUDE.md` 和 `docs/` 骨架，最后用验证矩阵和记忆文档收尾。核心是：先约束，后实现；不扩大范围；以用户要的最终结果验收。

Claude Code 适配：用 `Skill` 工具调用路由表里的 skill；从现有代码生成 `CLAUDE.md` 初稿用 `/init`；调研陌生代码库用 `Explore` / `general-purpose` subagent；安全审查用 `/security-review`。

## 入口

从 [SKILL.md](SKILL.md) 开始。它只做目录和路由，按当前阶段读取 `references/` 中的详细文档，不要一次性全部塞进上下文。

## 结构

```text
harness-project-development-claude/
├── SKILL.md                      # 入口：核心红线、阶段索引、子 skill 路由
├── superpowers-agents-guidelines.md  # Superpowers 工作流规范与触发条件（无前缀 skill 名）
├── README.md
├── references/
│   ├── 01-requirements-and-constraints.md
│   ├── 02-claude-md-and-docs.md
│   ├── 03-architecture-contracts.md
│   ├── 04-rpa-and-security.md
│   ├── 05-implementation-and-parallel-agents.md
│   ├── 06-verification-and-repair-loop.md
│   ├── 07-output-templates.md
│   ├── 08-memory-and-session-log.md
│   └── examples/
│       └── tauri-daily-report.md   # 填好的端到端范例
├── evals/
│   └── evals.json                # 行为评测用例
└── scripts/
    └── validate.py               # 结构 / eval / 密钥自校验
```

`references/` 已有 8 个文件，触及“每目录 ≤8 文件”上限；新增参考请放进子目录（如 `references/examples/`），不要直接加第 9 个文件。

## 命名约定

所有 skill 引用使用**无前缀**名（`brainstorming`、`writing-plans`、`test-driven-development` 等）。`superpowers-agents-guidelines.md` 与 SKILL.md 路由表保持同一套命名和同一组 skill。

## 校验

```bash
python scripts/validate.py
```

它会检查：`SKILL.md` frontmatter 完整、SKILL.md 引用的 `references/` 文件存在、`evals.json` 可解析且每条有 `id/prompt/expected_output/files`、`skill_name` 与 frontmatter 一致、全包无疑似真实密钥。退出码 0 表示全部通过。
