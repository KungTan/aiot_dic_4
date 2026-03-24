# AIoT 溫濕度即時儀表板 (Live Sensor Dashboard)

## 📖 專案簡介 (Introduction)

本專案示範如何透過 **Python**、**Streamlit** 與 **SQLite3** 建立一個即時的物聯網 (IoT) 感測器儀表板。
程式會自動模擬感測器數據（包含溫度與濕度），將數據做持久化儲存，並透過前端網頁動態且即時地視覺化呈現。非常適合做為 AIoT 數據收集與即時監控系統的基礎範例。

## ✨ 核心亮點 (Features)

- 📡 **後台數據模擬**：每隔 2 秒於背景自動隨機產出感測器數據 (溫度 20~35°C、濕度 40~70%)。
- 💾 **輕量化資料庫**：自動將所有產生的數據持久化寫入本地端 SQLite 資料庫 (`aiotdb.db`) 內的 `sensors` 資料表。
- ⚡ **即時動態更新**：不需頻繁重整整個瀏覽器頁面，儀表板會每兩秒從資料庫拉取最新 50 筆記錄，並以無縫刷新 (Seamless update) 的方式渲染。
- 📊 **智慧時間折線圖**：採用 `datetime` 時間序列做為 X 軸，確保圖表隨著時間推進不會擁擠，刻度清晰可見。
- 🗂️ **互動式資料表**：在圖表下方提供最新的原始資料紀錄表，支援點擊欄位快速排序與條件篩選 (Filter)。

## 🛠️ 系統需求與環境安裝 (Installation)

請確保您的系統環境已經安裝 Python (建議 3.8 以上版本)，接著請開啟終端機並安裝專案所需的依賴套件：

```bash
pip install streamlit pandas
```

## 🚀 如何執行 (Usage)

1. 開啟終端機 (命令提示字元或 PowerShell)，並切換到本專案所在的目錄：

   ```bash
   cd c:\Users\user\Desktop\aiot_dic_4
   ```

2. 輸入以下指令啟動 Streamlit 伺服器：

   ```bash
   uv run streamlit run app.py
   ```

3. 執行成功後，預設的網頁瀏覽器將會自動彈出並顯示儀表板 (通常網址會是在 `http://localhost:8501`)。

## 📂 專案結構 (File Structure)

```text
aiot_dic_4/
│
├── app.py             # 主程式：負責資料生成邏輯、資料庫寫入以及 Streamlit 前端網頁渲染
├── aiotdb.db          # SQLite3 資料庫 (這是在您第一次執行 app.py 後，自動在相同路徑下生成的檔案)
└── README.md          # 專案說明介紹文件 (本檔案)
```

## Result

![alt text](image.png)
