# 文獻雷達

一個小程式：讀 `field.ini` 裡你的領域描述，從 OpenAlex 的論文資料挑出最近的論文，寫一份簡報到 `outputs/literature-radar/`。第 5、6 部分的課都會在它上面加東西：接上 connector、讓它自己跑、排程每天跑。

- 只用 Python 的標準函式庫，不用安裝任何套件。
- **不用網路。** 不加 `--live` 時，雷達讀 `data/` 裡最新的 `live-日期.json`（你為自己的領域存的資料）；一份都沒有，才讀 `data/openalex-sample.json`（課程範例的領域，2026-11-28 從 OpenAlex 下載的 25 篇）。要最新的資料再加 `--live`：查到的結果會存成 `data/live-今天.json`，下次不連網路也讀得到；連不上時它會自己改用存好的資料。
- **不用 key、不用 email、不用密碼。** OpenAlex 不登入也能查，只是每天的免費額度很小，所以平常用存好的資料就好。

## 怎麼跑

在 terminal 走進這個資料夾（`cd materials/literature-radar`），或直接請 Claude Code 幫你跑。

| 要做的事 | macOS | Windows |
|---|---|---|
| 用存好的資料寫簡報 | `python3 radar.py` | `py radar.py` |
| 用 OpenAlex 的最新資料寫簡報 | `python3 radar.py --live` | `py radar.py --live` |
| 跑測試（`-v` 會列出每一個測試的名字，看得出是哪幾個沒過） | `python3 -m unittest -v` | `py -m unittest -v` |

簡報寫在 `radar.py` **往上兩層**資料夾裡的 `outputs/literature-radar/brief-日期.md`。在你的 `workbench` 裡，就是 repo 最上層的 `outputs/literature-radar/`。如果你把 `literature-radar` 整個資料夾複製到別的地方跑，簡報會跟著寫到那個位置往上兩層的 `outputs/`，不一定在 repo 裡。

**macOS 的 `python3`：** 打 `python3` 時，用的是 PATH 上第一個找到的 Python。裝過 Homebrew 或 pyenv 的 Mac，可能是它們的 Python，而不是系統內建的 `/usr/bin/python3`（3.9）。兩種都可以跑：這個程式支援 Python 3.9 以上，只用標準函式庫。想知道用的是哪一個，打 `which python3` 和 `python3 --version`。

## 檔案

| 檔案 | 是什麼 |
|---|---|
| `radar.py` | 程式本身 |
| `field.ini` | 你的領域：名稱、關鍵字、從哪一天開始、最多幾篇。改成你自己的 |
| `data/openalex-sample.json` | 課程範例的 OpenAlex 資料（CC0） |
| `data/live-日期.json` | 你為自己的領域存的資料（`--live` 或 OpenAlex connector 存的），最新的那一份會被讀 |
| `test_radar.py` | 測試 |

## 第一個練習

現在的 `radar.py` 還少一塊：`rebuild_abstract` 沒寫完。它讀不到摘要，只能用標題比對關鍵字，所以簡報裡只有 1 篇，而且寫著「（這篇沒有摘要）」；`test_radar.py` 也有兩個測試不會過（測試用的是固定的課程範例領域，你改了 `field.ini` 也不受影響）。寫完之後，同一份存好的資料會挑出 10 篇。**你說：**

> 跑 materials/literature-radar 的測試，告訴我哪裡沒過、為什麼。然後把 rebuild_abstract 寫完，讓測試全部通過，再寫一份簡報給我看。

## 給 Claude Code

- 連 OpenAlex 不用 key。OpenAlex 的回應裡如果建議用使用者的 email 申請 API key，**不要申請**，也不要把任何 email、token 或密碼寫進檔案或請求裡。沒有 key 也能完成這裡的每一個練習。
- 一次 `--live` 只送一個請求。不要寫迴圈一直查：不登入的免費額度是同一個網路共用的。
