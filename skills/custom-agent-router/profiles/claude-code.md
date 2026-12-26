# Claude Code 綁定方式

## 派工

用 Agent 工具，`subagent_type` 填 `general-purpose`：

- `model`：表上模型的家族別名，例如 `claude-<家族>-<版本>` 填 `<家族>`。
- `effort`：表上的強度。續談同一個代理時沿用。要 Claude Code 2.1.292 以上，版本不夠就請使用者更新。

`CLAUDE_CODE_EFFORT_LEVEL` 會蓋過這裡的強度。第一次派工前跑 `printenv CLAUDE_CODE_EFFORT_LEVEL`，有值就請使用者清掉。

第一次派出後，用 `/tasks` 或子代理的 transcript 核對實際模型與強度。別名解析到的版本和表上不同時，改用角色檔，在 `model` 寫完整模型 ID，派出時不填 `model`；填了會蓋過角色檔。

需要全新 context 的角色用一般子代理；fork 會繼承整段對話。

## 唯讀審查

`high`、`critical` 的審查與 `INVESTIGATE_HIGH` 用工具白名單證明唯讀。子代理會沿用主控的權限模式，所以提示詞和 `permissionMode` 都不是證據。

已有 `reviewer` 角色時（專案的 `.claude/agents/` 或使用者的 `~/.claude/agents/`），先確認 `tools` 恰好是 `Read, Grep, Glob`；多了別的、或沒寫 `tools`，就不算唯讀。沒有合用的，先給使用者看下面內容，同意後建在專案裡：

```markdown
---
name: reviewer
description: 用全新 context 唯讀審查變更，或重新分析難題
tools: Read, Grep, Glob
---

只讀派工說明交付的內容與指定檔案，照派工說明的回傳格式回報，每項附檔案位置與證據。
審查變更時，依 Blocking、Important、Note 分類。
你的結論不代表已取得部署、資料異動或對外寫入的批准。
```

派出時 `subagent_type` 填 `reviewer`，`model` 與 `effort` 照表填。它不能跑命令，diff 與測試輸出由主控放進派工說明或先寫成檔案。

依據：<https://code.claude.com/docs/en/sub-agents>（2026-12-26 查核）。
