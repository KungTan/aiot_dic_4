import streamlit as st
import sqlite3
import pandas as pd
import random
import time
from datetime import datetime

# 設定 Streamlit 頁面標題與佈局
st.set_page_config(page_title="Live Sensor Dashboard", layout="wide")
st.title("即時溫濕度數據儀表板 (Live Dashboard)")

import os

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
    # 隨機產生溫度 (20.0 ~ 35.0) 與濕度 (40.0 ~ 70.0)
    temperature = round(random.uniform(20.0, 35.0), 2)
    humidity = round(random.uniform(40.0, 70.0), 2)
    c.execute('''
        INSERT INTO sensors (timestamp, temperature, humidity)
        VALUES (?, ?, ?)
    ''', (timestamp, temperature, humidity))
    conn.commit()

# 連線至 SQLite3 資料庫
conn = init_db()

# 建立一個佔位符，用來在迴圈中不斷更新畫面內容，而不會讓整個網頁重整
placeholder = st.empty()

# 無窮迴圈：每隔 2 秒執行一次「產生數據」->「寫入資料庫」->「畫圖」
while True:
    # 1. 生成並寫入新數據 (條件1 & 條件2)
    insert_data(conn)
    
    # 2. 從 SQLite 當中讀取最新 50 筆數據 (條件3)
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
    
    # 3. 動態更新畫面
    with placeholder.container():
        col1, col2 = st.columns(2)
        
        # 取得最新一筆感測數據用於顯示大字體 Metric
        latest_temp = df.iloc[-1]['temperature']
        latest_hum = df.iloc[-1]['humidity']
        
        with col1:
            st.metric(label="最新溫度 (Temperature)", value=f"{latest_temp} °C")
            st.line_chart(data=df, x='timestamp', y='temperature', color="#ff2b2b")
            
        with col2:
            st.metric(label="最新濕度 (Humidity)", value=f"{latest_hum} %")
            st.line_chart(data=df, x='timestamp', y='humidity', color="#0068c9")
        
        # 4. 在圖表下方加入數據表格 (將順序反轉，讓最新資料在最上面)
        st.markdown("### 詳細數據記錄")
        display_df = df.sort_values('timestamp', ascending=False).reset_index(drop=True)
        st.dataframe(display_df, use_container_width=True, hide_index=True)
            
    # 5. 暫停 2 秒 (條件1: every 2 sec)
    time.sleep(2)
