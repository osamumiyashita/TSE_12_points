"""
STEP 2: Minimal Table Input Proof of Concept
==============================================

This is a standalone Streamlit app to test the table input concept
before integrating into the main app.py

Run with: streamlit run step2_table_poc.py
"""

import streamlit as st
import pandas as pd
from calculations import FinancialModel

st.set_page_config(page_title="Table Input POC", layout="wide")

st.title("📊 Excel-like Table Input - Proof of Concept")

# Input Mode Selector
st.markdown("### 入力モード選択")
input_mode = st.radio(
    "入力方式を選択してください",
    ["数式ベース (Formula)", "テーブル (Table)"],
    horizontal=True
)

if input_mode == "テーブル (Table)":
    st.info("📊 各年度の値を直接編集できます")
    
    # Initialize table data
    if 'table_data' not in st.session_state:
        st.session_state.table_data = pd.DataFrame({
            '年度': [f"FY{2025 + i}.03" for i in range(11)],
            '売上高 (百万円)': [1000 * (1.05 ** i) for i in range(11)],
            'NOPAT率 (%)': [10.5 + i * 0.35 for i in range(11)],
            'IC/S比率 (%)': [80.0 - i * 1.0 for i in range(11)],
            'WACC (%)': [8.0] * 11
        })
    
    # Editable table
    edited_table = st.data_editor(
        st.session_state.table_data,
        use_container_width=True,
        num_rows="fixed",
        column_config={
            '年度': st.column_config.TextColumn('年度', disabled=True),
            '売上高 (百万円)': st.column_config.NumberColumn('売上高 (百万円)', format="%.0f"),
            'NOPAT率 (%)': st.column_config.NumberColumn('NOPAT率 (%)', format="%.2f"),
            'IC/S比率 (%)': st.column_config.NumberColumn('IC/S比率 (%)', format="%.2f"),
            'WACC (%)': st.column_config.NumberColumn('WACC (%)', format="%.2f")
        },
        hide_index=True
    )
    
    st.session_state.table_data = edited_table
    
    # Additional parameters
    col1, col2, col3 = st.columns(3)
    with col1:
        tax_rate = st.number_input("実効税率 (%)", value=30.0)
        perp_growth = st.number_input("永久成長率 (%)", value=2.0)
    with col2:
        book_value = st.number_input("株主資本簿価 (百万円)", value=1000.0)
        market_cap = st.number_input("時価総額 (百万円)", value=5000.0)
    with col3:
        share_index = st.number_input("発行株式指数", value=1000000.0)
        market_cap_date = st.date_input("時価総額計測日", value=pd.to_datetime('2025-11-15'))
    
    # Calculate button
    if st.button("🔄 計算実行", type="primary"):
        st.success("✅ Table mode calculation would run here!")
        st.write("Table data:")
        st.dataframe(st.session_state.table_data)
        
        st.write("Additional parameters:")
        st.write(f"- Tax Rate: {tax_rate}%")
        st.write(f"- Perpetual Growth: {perp_growth}%")
        st.write(f"- Book Value: ¥{book_value}M")
        st.write(f"- Market Cap: ¥{market_cap}M")

else:
    st.info("📐 Formula mode - use existing app.py")
    st.write("This POC focuses on table mode. Use the main app for formula mode.")

st.markdown("---")
st.markdown("**Status**: POC working! Ready for Step 3 (integrate into main app)")
