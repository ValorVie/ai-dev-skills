# Changelog

## Unreleased

- `custom-agent-router` 改版：
  - 角色改成 `LIGHT`、`EXEC`、`EXEC_HIGH`、`INVESTIGATE`、`INVESTIGATE_HIGH`、`REVIEW`、`REVIEW_HIGH`。`light_worker`、`standard_builder`、`reviewer` 依序對應 `LIGHT`、`EXEC`、`REVIEW`；`expert` 改名高階執行 `EXEC_HIGH`，`reanalyst` 改名高階調查 `INVESTIGATE_HIGH`。
  - 模型表改放 `models/models.conf`，用同目錄的 `read-model-role.sh` 讀。專案有 `docs/agents/models.conf` 時只讀專案那份。
  - Claude 的 `EXEC` 強度由 `high` 改成 `low`，兩家的高階調查改成 `max`。
  - `critical` 改成執行前先審計畫與回復方式；改正式環境或正式資料一律是 `critical`。
  - 失敗後換誰改成先問原因確不確定，並拿掉「主控和重新分析角色同模型就不派」。
  - 派工時直接指定模型與強度，移除兩份專案設定引導與 `profiles/bindings.md`，只保留唯讀審查角色的範本。已建立的專案角色檔不受影響，可自行刪除。
- 新增 `think-deeper` 與 `think-max`，只在 Claude Code 有效：`think-deeper` 讓代理在兩類情況把當輪推理強度升到 xhigh（同一個問題第二次被看得到的檢查判定失敗；要定失敗代價高或事後驗不出來的做法之前），`think-max` 只有使用者能叫，當輪用 max。validator 的 frontmatter 允許清單加入 `effort` 與 `disable-model-invocation`；skill collection 更新為 22 個 skills。
- 新增 `beads-server-migration`，提供 Beads 伺服器模式切換與退回流程；skill collection 更新為 20 個 skills。
- `custom-skills-doc-updater` 改寫成「範圍 → 變更類型與要看的文件 → 更新方式 → 完成檢查」：未指定範圍時直接分析最近 1 個 commit，不再跳出選單；移除逐步驟的中間報告範本，以及已不存在的 `sources/`、`.standards/`、`agents/claude/README.md`、`commands/claude/README.md` 路徑。
- `custom-skill-creator` 的輸出格式範例改用一般語氣（不再示範全大寫 ALWAYS），benchmark schema 範例的模型 ID 改為佔位字串。
- `custom-skills-ecc-analyze` 移除已退役的 `uds` 與寫死的 skill 數量。
- `custom-skills-ecc-analyze`、`custom-skills-dev`、`custom-skills-doc-updater` 的 description 移除觸發片語清單，保留 Use when 的意圖說明。
- `cloud-infrastructure-security`、`custom-skills-tool-overlap-analyzer`、`custom-skills-plan-analyze`、`custom-skills-upstream-ops` 的 description 移除觸發片語清單；中英文雙語的清單改成一句說明中英文需求都適用。
- `custom-skills-upstream-ops` 隨 ai-dev 退役 UDS：移除 `uds-check` 模式與 `scripts/check_uds.py`，`overlap` 不再產生 `.standards/profiles/overlaps.yaml` 片段，audit／maintenance／install-methods 移除 UDS 範例。
- `first-principles` 升為 v0.3.1：description 的 17 個觸發片語改成一段情境說明；README 註明這是相對上游唯一的修改。
- 移除 `work-log-claude`。工作日誌改由 ai-dev 專案範本提供的 `work-log-codex` 處理，Claude Code 與 Codex 共用同一套解析器；只讀 Claude Code 紀錄時用範本的 `.claude/skills/work-log-claude` 薄包裝。skill collection 更新為 19 個 skills。
- `custom-skills-doc-writer` 新增 `references/headings-and-parentheses.md`，動筆前先讀：標題只標分類或階段、用短詞組，答案與提醒寫在標題下的第一句；括號只解釋前一個詞，不替整個標題或整句話貼標籤。審查清單原本要求把「像模板分類」的標題改成讀者問題，改成檢查標題有沒有被寫成整句。
- `custom-skills-doc-writer` 新增〈對外正式文件〉用詞規則：要給組織以外的人看的文件，尤其是交給政府機關的，一句話描述的概念有通用名詞時改用名詞，欄名、表名與標題用名詞片語，不寫口語；名詞要查得到出處，換詞不改變事實與確定程度。原本的「普通用詞優先」改為適用內部文件與操作步驟。寫作小卡、標題與括號頁、審查清單同步加上，另加一個 eval。

## 0.1.2 - 2026-09-29

- 新增 `safe-run`，依 host-aware、task-isolated 與 mixed workflow 在 harness 原生沙盒與 OpenShell 之間路由。
- OpenShell 路徑要求先確認 NVIDIA/OpenShell skills；若未安裝，執行 `npx skills add NVIDIA/OpenShell`。
- skill collection 更新為 20 個 skills。

## 0.1.1 - 2026-08-28

- 新增 `.claude-plugin/plugin.json`，讓 `npx skills` 將 19 個 skills 顯示為可整組選取的 `Ai Dev Skills` collection。
- validator 會檢查 plugin collection 與 canonical skill inventory 完全一致。

## 0.1.0 - 2026-08-28

- 從 `ValorVie/custom-skills` 抽離 19 個第一方 skills。
- 將 `custom-simplify` 來源目錄正規化為 canonical ID `simplify`。
- 清理內部範例與 private paths，修正跨 agent 安裝路徑及 escaping links。
- 加入 repository-level canonical ID、relative link 與公開邊界驗證。

初始 snapshot 來源 commit：custom-skills 2026-08-25 的提交「add eli5 SKILL」。
