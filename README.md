# VTuber 直播看板

GitHub 每 15 分鐘自動向 Holodex 抓一次資料，並更新你的網頁。

## 上線步驟

1. 登入 https://holodex.net ，點右上角頭像，在 Account Settings 產生 API 金鑰。
2. 在 GitHub 建立一個 **Public** 儲存庫，預設分支用 `main`。
3. 到 Settings → Pages，把 Source 選為 **GitHub Actions**。
4. 到 Settings → Secrets and variables → Actions，按 New repository secret。
   名稱填 `HOLODEX_API_KEY`，內容貼上金鑰。不要把金鑰寫進任何檔案。
5. 上傳 `index.html`、`fetch.py`、`config.json`。
6. 按 Add file → Create new file，檔名輸入 `.github/workflows/update.yml`，
   貼上壓縮檔裡同名檔案的內容後送出。（`.github` 是隱藏資料夾，直接拖曳容易漏掉。）
7. 到 Actions 分頁等它跑完，網址會顯示在執行結果和 Settings → Pages。

## 改要追蹤誰

編輯 `config.json`：

- `orgs`：Holodex 上的團體名稱，拼法要和 Holodex 完全一致。
- `channels`：個別頻道的 YouTube 頻道 ID（`UC` 開頭），例如 `["UCxxxx", "UCyyyy"]`。
- `upcoming_hours`：團體要列出幾小時內的預定直播，預設 168（7 天）。

## 收藏日曆

- 「收藏頻道」：這個頻道之後的直播都會自動排進日曆。只限 `config.json` 有追蹤到的頻道。
- 「這場加入日曆」：只收藏這一場。
- 收藏存在你目前的瀏覽器裡，換裝置或清除瀏覽資料就不會保留。
- 過去的直播只會顯示你開著或打開過網頁時抓到的，保留 30 天。

## 在自己電腦上試

Mac / Linux：

    HOLODEX_API_KEY=你的金鑰 python3 fetch.py
    python3 -m http.server 8000

Windows PowerShell：

    $env:HOLODEX_API_KEY="你的金鑰"
    python fetch.py
    python -m http.server 8000

然後開啟 http://localhost:8000 。

## 注意

- GitHub 的排程可能延遲幾分鐘以上。
- 公開儲存庫 60 天沒有活動時，GitHub 會停用排程，到 Actions 分頁重新啟用即可。
- 抓取失敗時，網頁會保留上一次的資料；超過 90 分鐘沒更新，頁面會顯示提醒。
- 請保留頁尾的 Holodex 連結，並遵守 https://docs.holodex.net 的使用條款。
