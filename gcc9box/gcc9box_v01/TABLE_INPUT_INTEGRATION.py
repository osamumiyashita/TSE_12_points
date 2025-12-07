# Excel-like Table Input Integration for app.py
# This file contains the code to add to app.py for table input mode

# Add this import at the top of app.py (after other imports)
# from database import ScenarioDatabase

# Add this after the unit selector section (around line 182)
TABLE_INPUT_CODE = """
# Input Mode Selector
st.markdown("### 入力モード選択")
input_mode = st.radio(
    "入力方式を選択してください",
    ["数式ベース入力 (Formula-based)", "Excel風テーブル入力 (Table-based)"],
    horizontal=True,
    help="数式ベース: 初期値と成長率で自動計算 | テーブル: 各年度の値を直接入力"
)

# Table Mode
if input_mode == "Excel風テーブル入力 (Table-based)":
    st.info("📊 各年度の値を直接編集できます。Excelのように表を編集してください。")
    
    # Initialize default table data if not in session state
    if 'table_data' not in st.session_state:
        fiscal_year_base = 2025
        st.session_state.table_data = pd.DataFrame({
            '年度': [f"FY{fiscal_year_base + i}.03" for i in range(11)],
            '売上高 (百万円)': [1000 * (1.05 ** i) for i in range(11)],
            'NOPAT率 (%)': [10.5 + i * 0.35 for i in range(11)],
            'IC/S比率 (%)': [80.0 - i * 1.0 for i in range(11)],
            'WACC (%)': [8.0] * 11
        })
    
    st.markdown("#### 📅 年度別データ入力")
    
    # Display editable table
    edited_table = st.data_editor(
        st.session_state.table_data,
        use_container_width=True,
        num_rows="fixed",
        column_config={
            '年度': st.column_config.TextColumn('年度', disabled=True, width="medium"),
            '売上高 (百万円)': st.column_config.NumberColumn('売上高 (百万円)', format="%.0f", width="medium"),
            'NOPAT率 (%)': st.column_config.NumberColumn('NOPAT率 (%)', format="%.2f", width="medium"),
            'IC/S比率 (%)': st.column_config.NumberColumn('IC/S比率 (%)', format="%.2f", width="medium"),
            'WACC (%)': st.column_config.NumberColumn('WACC (%)', format="%.2f", width="medium")
        },
        hide_index=True
    )
    
    st.session_state.table_data = edited_table
    
    # Additional parameters
    st.markdown("#### ⚙️ その他のパラメーター")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        table_tax_rate = st.number_input("実効税率 (%)", value=30.0, step=0.1, key="table_tax")
        table_perpetual_growth = st.number_input("永久成長率 (%)", value=2.0, step=0.1, key="table_perp")
    with col_b:
        table_book_value = st.number_input("株主資本簿価 (百万円)", value=1000.0, step=100.0, key="table_bv")
        table_market_cap = st.number_input("時価総額 (百万円)", value=5000.0, step=100.0, key="table_mc")
    with col_c:
        table_share_index = st.number_input("発行株式指数", value=1000000.0, step=1000.0, key="table_si")
        table_market_cap_date = st.date_input("時価総額計測日", value=pd.to_datetime('2025-11-15'), key="table_mcd")
    
    # Calculate button for table mode
    if st.button("🔄 計算実行 (テーブルモード)", type="primary", use_container_width=True):
        st.session_state['run_calculation'] = True
        st.session_state['calc_mode'] = 'table'
        st.rerun()

# Formula Mode
elif input_mode == "数式ベース入力 (Formula-based)":
    st.info("📐 初期値と成長率を入力すると、自動的に各年度の値が計算されます。")
"""

# Replace the calculation section (around line 358) with this:
CALCULATION_CODE = """
# --- Calculation & Results ---
# Check if calculation should run
if submitted or st.session_state.get('run_calculation', False):
    calc_mode = st.session_state.get('calc_mode', 'formula')
    
    if calc_mode == 'table':
        # Table mode calculation
        calc_inputs = {}
        calc_inputs['year'] = st.session_state.table_data['年度'].iloc[0].replace('FY', '').replace('.', '-')
        calc_inputs['table_mode'] = True
        calc_inputs['table_data'] = st.session_state.table_data.copy()
        calc_inputs['taxRate'] = table_tax_rate / 100.0
        calc_inputs['perpetualGrowth'] = table_perpetual_growth / 100.0
        calc_inputs['bookValueEquity'] = table_book_value * 1000000  # Convert to Yen
        calc_inputs['marketCap'] = table_market_cap * 1000000
        calc_inputs['marketCapDate'] = str(table_market_cap_date)
        calc_inputs['shareIndex'] = table_share_index
        
        # Reset run_calculation flag
        st.session_state['run_calculation'] = False
        
    else:
        # Formula mode calculation (existing code)
        calc_inputs = st.session_state.inputs.copy()
        # Convert percentages to decimals
        calc_inputs['growthRate'] = calc_inputs['growth_rate'] / 100.0
        calc_inputs['marginChange'] = calc_inputs['margin_change'] / 100.0
        calc_inputs['icRatio'] = calc_inputs['ic_ratio'] / 100.0
        calc_inputs['icRatioChange'] = calc_inputs['ic_ratio_change'] / 100.0
        calc_inputs['taxRate'] = calc_inputs['tax_rate'] / 100.0
        calc_inputs['wacc'] = calc_inputs['wacc'] / 100.0
        calc_inputs['perpetualGrowth'] = calc_inputs['perpetual_growth'] / 100.0
        
        # Map keys to match calculations.py expectation
        calc_inputs['year'] = calc_inputs['initial_year']
        calc_inputs['revenue'] = calc_inputs['revenue']
        calc_inputs['opProfit'] = calc_inputs['op_profit']
        calc_inputs['ic'] = calc_inputs['ic']
        calc_inputs['shareIndex'] = calc_inputs['share_index']
        calc_inputs['marketCap'] = calc_inputs['market_cap']
        calc_inputs['marketCapDate'] = str(calc_inputs['market_cap_date'])
        calc_inputs['bookValueEquity'] = calc_inputs['book_value_equity']
        calc_inputs['table_mode'] = False

    model = FinancialModel()
    df, summary = model.calculate(calc_inputs)
    
    # Rest of results display code remains the same...
"""

print("Integration code prepared. Ready to apply to app.py")
