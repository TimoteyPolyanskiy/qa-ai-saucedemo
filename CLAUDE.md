@AGENTS.md

# Claude Code notes

- Workflow commands `/get-case [TC-NN]`, `/analyze-case TC-NN`, `/automate-case TC-NN` are the skills in
  `.claude/skills/<name>/SKILL.md` (`argument-hint`, `$ARGUMENTS`, `allowed-tools`); the model can also call
  them with the Skill tool. Claude Code merged custom commands into skills: a `.claude/commands/<name>.md`
  with the same name is shadowed by the skill (verified, see `docs/demo/workflow/00_name_conflict.md`), so
  there is one file per workflow step. Other commands (`.claude/commands/`): `/gen-test`, `/review-qa`,
  `/analyze-fail`.
- Hooks are wired in `.claude/settings.json`. The pre-hook is registered on `UserPromptSubmit` and on
  `PreToolUse` (Bash|Skill); whichever fires first handles the case (markers in `reports/.pre_hook/`).
- Subagents in `.claude/agents/`: `qa-reviewer` (Read/Grep/Glob only), `test-writer` (Read/Write/Edit/Bash).
  `automate-case` may delegate writing to `test-writer`.
- MCP: enable the project servers once (`/mcp` or `enabledMcpjsonServers` in `.claude/settings.local.json`).
  Tools appear as `mcp__allure-ci__*` and `mcp__playwright__*`.
- Headless demo runs: `bash docs/demo/workflow/run_claude.sh <name> "<prompt>"` (Sonnet, saves prompt,
  stream and transcript to `docs/demo/workflow/`).
