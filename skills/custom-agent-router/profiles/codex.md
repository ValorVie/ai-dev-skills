# Codex 綁定方式

## 派工

用 `spawn_agent`：

- `model`、`reasoning_effort`：表上的值。工具說明要求使用者明確指定才填 `model`；使用者選用這張表，就是明確指定。
- `agent_type`：不填。角色檔裡的模型與強度會蓋過這裡指定的。
- `fork_turns`：填 `none`，派工說明帶齊需要的內容。
- 並行數不超過 runtime 剩餘的 slot。

第一次派出後，從 runtime metadata 核對實際模型與強度。

## 唯讀審查

從可寫的 session 派出的子代理不保證唯讀；角色檔的 `sandbox_mode`、提示詞和 `approval_policy` 都不是證據。`high`、`critical` 的審查與 `INVESTIGATE_HIGH` 開獨立的唯讀 session：

```bash
codex exec --sandbox read-only -m <模型> --effort <強度> "<派工說明>" </dev/null
```

`</dev/null` 要留著：stdin 沒關時它會一直等，不會開始。

依據：Codex CLI 0.180.0 的 `spawn_agent` 參數與 `codex exec --help`（2026-12-26 查核）。
