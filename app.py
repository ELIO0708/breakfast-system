import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime, timedelta
import pandas as pd

# --- 1. 初始化連線 ---
def init_connection():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("your_key.json", scope)
    client = gspread.authorize(creds)
    return client.open("Breakfast_Data").sheet1

sheet = init_connection()

# --- 2. 介面標題 ---
st.title("🏨 飯店早餐管理系統 (同步版)")

# --- 3. 數據輸入區 ---
with st.container():
    st.subheader("📝 旅客登記")
    
    # 日期多選 (Individual Date Selection)
    today_str = datetime.now().strftime('%Y-%m-%d')
    date_options = [(datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(5)]
    selected_dates = st.multiselect("選擇用餐日期 (可多選)：", options=date_options, default=[today_str])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        room_no = st.text_input("房號", placeholder="例: 502")
    with col2:
        adults = st.number_input("大人", min_value=0, value=1)
    with col3:
        kids = st.number_input("小孩", min_value=0, value=0)

    if st.button("🚀 確認同步", use_container_width=True):
        if room_no and selected_dates:
            new_data = [[d, room_no, adults, kids, datetime.now().strftime("%H:%M")] for d in selected_dates]
            sheet.append_rows(new_data)
            st.success(f"已成功登記！房號 {room_no} 分別於 {len(selected_dates)} 個日期顯示。")
            st.balloons()
        else:
            st.warning("請完整填寫房號與日期。")

st.divider()

# --- 4. 即時儀表板 (Real-time Dashboard) ---
st.subheader(f"📊 今日統計 ({today_str})")

# 從 Google Sheets 抓取所有資料來分析
all_data = sheet.get_all_records()
if all_data:
    df = pd.DataFrame(all_data)
    # 篩選出日期等於今天的資料
    today_df = df[df['日期'] == today_str]
    
    if not today_df.empty:
        total_adults = today_df['大人'].sum()
        total_kids = today_df['小孩'].sum()
        
        c1, c2, c3 = st.columns(3)
        c1.metric("今日總大人", f"{total_adults} 位")
        c2.metric("今日總小孩", f"{total_kids} 位")
        c3.metric("總房間數", f"{len(today_df)} 間")
        
        with st.expander("查看今日詳細房號清單"):
            st.table(today_df[['房號', '大人', '小孩']])
    else:
        st.write("今日暫無登記資料。")