# 來源與授權

這個 repo 裡每一個檔案的來源和授權，一個檔案一行。之後從外面放進來的檔案，也請記在這裡（可以請 Claude Code 幫你加）。

| 檔案 | 來源 | 授權 | 改了什麼 |
|---|---|---|---|
| `materials/p2-workbench/index.html` | MDN，[beginner-html-site-styled](https://github.com/mdn/beginner-html-site-styled) 的 `index.html`（commit `6c7a360ddb4a0d75be06044bf8a914f260ff10c7`，2026-07-08） | CC0 1.0（該 repo 的 `LICENSE`） | 保留原本的結構（標題、段落、清單、連結）和樣式表連結；內容換成繁體中文的研究者自我介紹範例；`lang` 改成 `zh-Hant-TW`；拿掉從網路載入的 Google Fonts 連結（沒有網路也能打開）；拿掉 Firefox 標誌圖片和介紹 Mozilla 的文字（CC0 不包含商標權）；最後加一行註明來源。 |
| `materials/p2-workbench/styles/style.css` | 同上，`styles/style.css`（同一個 commit） | CC0 1.0 | 沒有改。 |
| `materials/literature-radar/README.md` | 工作坊原創 | CC0 1.0 | — |
| `materials/literature-radar/radar.py` | 工作坊原創 | CC0 1.0 | — |
| `materials/literature-radar/field.ini` | 工作坊原創 | CC0 1.0 | — |
| `materials/literature-radar/test_radar.py` | 工作坊原創 | CC0 1.0 | — |
| `materials/literature-radar/data/openalex-sample.json` | OpenAlex API（<https://api.openalex.org/works>），2026-11-28 下載，查詢條件寫在檔案的 `about` 裡 | CC0 1.0（OpenAlex：「Every record is released under a CC0 public-domain license」，<https://help.openalex.org/access/pricing/>） | 只留下 `radar.py` 會讀的欄位；作者只留名字；加上 `about` 說明來源。 |
| `materials/b4-unattended/unattended-card.md` | 工作坊原創（原本在課程的 `b4-unattended` 教材包） | CC0 1.0 | — |
| `materials/p6-permissions/settings-example.json` | 工作坊原創，規則語法見 <https://code.claude.com/docs/en/permissions> | CC0 1.0 (boss's default, pending the owner) | — |
| `README.md` | 工作坊原創 | CC0 1.0 | — |
| `CLAUDE.md` | 工作坊原創 | CC0 1.0 | — |
| `SOURCES.md` | 工作坊原創 | CC0 1.0 | — |
| `.gitignore` | 工作坊原創 | CC0 1.0 | — |
| `.claude/settings.json` | 工作坊原創：Claude Code 的專案設定，擋住 Claude 讀 `private/raw/`（拒絕規則和一個 PreToolUse hook；hook 也擋沒排除 `private/` 的整個資料夾搜尋） | CC0 1.0 | — |
| `my-build/.claude/settings.json` | 工作坊原創：最上層那份 `.claude/settings.json` 的 private/raw/ 拒絕規則和 PreToolUse hook，外加 `materials/p6-permissions/settings-example.json` 的 `deny`（推送、curl／wget、瀏覽器工具、Gmail）。從 `my-build/` 啟動 `claude` 時只載入這一份，所以這幾條規則也放在這裡 | CC0 1.0 | — |
| `materials/README.md` | 工作坊原創 | CC0 1.0 | — |
| `notes/README.md` | 工作坊原創 | CC0 1.0 | — |
| `outputs/README.md` | 工作坊原創 | CC0 1.0 | — |
| `my-build/README.md` | 工作坊原創 | CC0 1.0 | — |
