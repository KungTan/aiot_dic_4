# AIoT 即時溫濕度數據儀表板 (Live Sensor Dashboard)

本專案示範如何透過 Python 與 Streamlit 建立一個即時的感測器儀表板，搭配 SQLite 輕量級資料庫進行資料儲存與讀取。

## 1. 系統功能需求
根據您的需求，本專案達成了以下三個核心條件：
1. **即時數據生成**：每隔 2 秒隨機產生一次溫濕度數據 (溫度 20.0~35.0 °C、濕度 40.0~70.0 %)。
2. **資料儲存**：將每次產生的數據自動 `INSERT` 到 SQLite3 資料庫 (`aiotdb.db`) 內的 `sensors` 資料表中。
3. **動態呈現**：利用 Streamlit 即時 (`dynamic`) 從資料庫 `QUERY` 最新 50 筆數據，並繪製成動態折線圖，畫面每 2 秒自動刷新一次且不重整網頁。

## 2. 常見問題與解決方案

### Q1: 我的 `aiotdb.db` 在哪裡？
- **解答**：程式碼中使用了 `os.path.abspath(__file__)` 來定位，因此 `aiotdb.db` **固定會生成在與 `app.py` 相同的資料夾底下**（例如您的 `c:\Users\user\Desktop\aiot_dic_4\aiotdb.db`）。
- **注意**：必須要「實際執行程式」後，這個 `.db` 檔案兩秒後才會被自動建立出來，單純放著 Python 檔是不會有資料庫的。

### Q2: 執行時顯示 `無法辨識 'streamlit' 詞彙是否為 Cmdlet...`？
- **解答**：這通常是因為沒有安裝 Streamlit，或是安裝了但 Windows 的環境變數 (PATH) 沒有設定好。
- **解決方式**：
  1. 請確保已安裝套件：`pip install streamlit pandas`
  2. 避開環境變數問題，改用這行指令來啟動：**`python -m streamlit run app.py`**

### Q3: Streamlit 的時間軸 (X軸) 擠在一起太密怎麼辦？底部能加表格嗎？
- **時間軸優化**：字串類型的時間會被 Streamlit 當作「類別」而全部擠算在 X 軸上。透過 `df['timestamp'] = pd.to_datetime(df['timestamp'])` 將時間轉為標準 `datetime` 物件，Streamlit 就會自動智慧化地計算時間刻度間距。
- **加入詳細數據表**：透過 `st.dataframe(df, hide_index=True)` 方法放在圖表下方，就能顯示和截圖一樣，自帶 **過濾 (Filter)**、**排序** 功能的互動式數據表！

---

## 3. 完整程式碼 (`app.py`)

只要將以下程式碼儲存為 `app.py`，開啟終端機並透過 `python -m streamlit run app.py` 即可執行運作。

```python
import streamlit as st
import sqlite3
import pandas as pd
import random
import time
from datetime import datetime
import os

# 設定 Streamlit 頁面標題與佈局
st.set_page_config(page_title="Live Sensor Dashboard", layout="wide")
st.title("即時溫濕度數據儀表板 (Live Dashboard)")

# 確保資料庫建立在與 app.py 相同的資料夾底下
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'aiotdb.db')

# 初始化資料庫與資料表
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sensors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME,
            temperature REAL,
            humidity REAL
        )
    ''')
    conn.commit()
    return conn

# 隨機產生數據並插入資料庫
def insert_data(conn):
    c = conn.cursor()
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    # 隨機產生溫度 (20~35) 與濕度 (40~70)
    temperature = round(random.uniform(20.0, 35.0), 2)
    humidity = round(random.uniform(40.0, 70.0), 2)
    c.execute('''
        INSERT INTO sensors (timestamp, temperature, humidity)
        VALUES (?, ?, ?)
    ''', (timestamp, temperature, humidity))
    conn.commit()

# 連線至 SQLite3 資料庫
conn = init_db()

# 建立一個佔位符，用來在迴圈中不斷更新畫面內容
placeholder = st.empty()

# 無窮迴圈：每 2 秒執行一次「產生數據」->「寫入資料庫」->「畫圖」
while True:
    insert_data(conn)
    
    # 從 SQLite 當中讀取最新 50 筆數據
    df = pd.read_sql_query('''
        SELECT timestamp, temperature, humidity 
        FROM sensors 
        ORDER BY id DESC 
        LIMIT 50
    ''', conn)
    
    # 將數據排序回時間遞增順序以便繪製折線圖
    df = df.sort_values('timestamp')
    
    # 轉換時間格式，讓 Streamlit 自動聰明地調整 X 軸（時間軸）刻度，避免擠成一團
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # 動態更新畫面
    with placeholder.container():
        col1, col2 = st.columns(2)
        
        latest_temp = df.iloc[-1]['temperature']
        latest_hum = df.iloc[-1]['humidity']
        
        with col1:
            st.metric(label="最新溫度 (Temperature)", value=f"{latest_temp} °C")
            st.line_chart(data=df, x='timestamp', y='temperature', color="#ff2b2b")
            
        with col2:
            st.metric(label="最新濕度 (Humidity)", value=f"{latest_hum} %")
            st.line_chart(data=df, x='timestamp', y='humidity', color="#0068c9")
        
        # 在圖表下方加入數據表格 (將順序反轉，讓最新資料在最上面)
        st.markdown("### 詳細數據記錄")
        display_df = df.sort_values('timestamp', ascending=False).reset_index(drop=True)
        st.dataframe(display_df, use_container_width=True, hide_index=True)
            
    # 暫停 2 秒
    time.sleep(2)
```
