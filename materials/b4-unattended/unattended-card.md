# 自己跑的那一部分：一張卡

把這張卡填好，存成 `my-build/unattended.md`。每一格一兩行就夠；不確定的寫「待確認」。

```text
# 自己跑的那一部分：<名稱>

## 做什麼
一句話：它每次跑完，留下什麼。

## 多久一次
每天 / 每週 / 平日 / 每小時（雲端最少一小時一次）。

## 在哪裡跑
Claude 的排程任務（claude.ai 或桌面版 app）/ Claude Code 的雲端排程 / 桌面版的本機排程。為什麼選這個。

## 讀什麼
它要讀的資料或網站。要本機檔案嗎？要 repo 嗎？要 connector 嗎？

## 寫到哪裡
輸出放在哪個資料夾、哪個檔名。

## 不可以做的事
例如：不 push 到 main、不寄信、不刪檔案、不用我的 email 申請任何東西。

## 交給它的那段話（prompt）
<完整的一段話，照這段建立排程>
```

規則：

- 只用 Claude 自己的排程或雲端 session。Anthropic 的條款不允許第三方工具用你的 Pro、Max 方案帳號代跑，所以不要用你的 Claude 訂閱去驅動別家的 agent。
- 密碼、token、key 不寫進 prompt，也不寫進雲端環境的變數。
- 雲端排程的網路預設是 Limited，連不到 OpenAlex 的網址；要查新論文，prompt 裡寫「用 OpenAlex connector 查，出版日期只查到今天，每篇都帶出版日期（publication_date）」（connector 不受這個限制；不限日期的話，排最前面的常是還沒出版的論文）。
- 雲端排程的時鐘是 UTC，比台北慢 8 小時，早上 8 點前跑的時候，它的「今天」還是台北的昨天；prompt 裡用日期替檔案或分支命名的話，寫「用台北時間（UTC+8）的日期」。
- 雲端排程跑完的東西只留在雲端，prompt 最後要寫「把結果存成一個版本，push 到一條 claude/ 開頭的新分支」；沒寫的話，workbench 的 CLAUDE.md 規定你說了才 push，結果就跟著雲端環境一起不見。
