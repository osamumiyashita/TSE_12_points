
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import io
import math
from calculations import FinancialModel
from database import ScenarioDatabase

import datetime
from ai_features import ai_scenario_analyzer
from calculator import render_calculator
from excel_calc import render_multi_calc_section, render_calc_input

# Helper function for formatting numbers with dynamic decimal places
def format_number(value, decimal_places=2, use_comma=True):
    """Format number with specified decimal places and optional comma separator"""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "0"

    if decimal_places == 0:
        formatted = f"{value:.0f}"
    else:
        formatted = f"{value:.{decimal_places}f}"

    if use_comma:
        # Add comma separators for thousands
        parts = formatted.split('.')
        parts[0] = f"{int(parts[0]):,}"
        formatted = '.'.join(parts) if len(parts) > 1 else parts[0]

    return formatted

# Helper function to format decimal as percentage
def format_as_percentage(value, decimal_places=2):
    """Format decimal value as percentage (e.g., 0.05 -> 5.00%)"""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "0.00%"
    percentage = value * 100
    return f"{percentage:.{decimal_places}f}%"

# Page Config
st.set_page_config(
    page_title="EVA Projection & Waterfall Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS ---
st.markdown("""
<style>
    /* Global Font & Background */
    .stApp {
        background: white;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
    }
    
    /* Header */
    .header-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2rem;
        border-bottom: 6px solid #ffd700;
        border-radius: 10px 10px 0 0;
        color: white;
        margin-bottom: 2rem;
    }
    .header-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    .header-subtitle {
        font-size: 1.2rem;
        opacity: 0.9;
    }

    /* Input Section */
    .input-container {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        margin-bottom: 2rem;
    }
    .section-title {
        color: #1e3c72;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
    }
    
    /* Cards */
    .metric-card {
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        text-align: center;
        height: 100%;
    }
    .metric-label { font-size: 0.9rem; opacity: 0.9; margin-bottom: 0.5rem; }
    .metric-value { font-size: 2rem; font-weight: 700; }
    .metric-unit { font-size: 0.9rem; opacity: 0.85; margin-top: 0.5rem; }
    
    /* Custom Colors for Cards */
    .card-x1 { background: linear-gradient(135deg, #1f4788 0%, #152f5f 100%); }
    .card-x2 { background: linear-gradient(135deg, #28a745 0%, #1e7e34 100%); }
    .card-growth { background: linear-gradient(135deg, #dc3545 0%, #b02a37 100%); }
    .card-x14 { background: linear-gradient(135deg, #17a2b8 0%, #138496 100%); }
    .card-x15 { background: linear-gradient(135deg, #ffc107 0%, #e0a800 100%); color: #333 !important; }
    .card-x16 { background: linear-gradient(135deg, #6f42c1 0%, #5a32a3 100%); }

    /* Unit Selector */
    .unit-selector-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    /* Buttons */
    .math-symbol {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e3c72;
        text-align: center;
        display: flex;
        align-items: center;
        justify-content: center;
        height: 100%;
        min-height: 150px;
        margin: auto 0;
    }

    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.5rem 2rem;
        transition: all 0.3s;
    }
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #f8f9fa;
        border-radius: 5px;
    }

    /* Zoom functionality */
    .stApp {
        transition: transform 0.2s ease;
        transform-origin: top left;
    }

    /* Zoom indicator */
    .zoom-indicator {
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: rgba(30, 60, 114, 0.9);
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 14px;
        z-index: 9999;
        display: none;
        animation: fadeInOut 2s ease;
    }

    @keyframes fadeInOut {
        0% { opacity: 0; }
        20% { opacity: 1; }
        80% { opacity: 1; }
        100% { opacity: 0; }
    }

    .zoom-controls {
        position: fixed;
        bottom: 20px;
        left: 20px;
        background: white;
        border: 2px solid #1e3c72;
        border-radius: 10px;
        padding: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        z-index: 9998;
        display: flex;
        gap: 10px;
        align-items: center;
    }

    .zoom-btn {
        background: #1e3c72;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 5px 10px;
        cursor: pointer;
        font-size: 16px;
        transition: background 0.2s;
    }

    .zoom-btn:hover {
        background: #2a5298;
    }

    .zoom-level {
        font-size: 14px;
        font-weight: bold;
        color: #1e3c72;
        min-width: 50px;
        text-align: center;
    }
</style>

<script>
(function() {
    let zoomLevel = 100;
    const zoomStep = 10;
    const minZoom = 50;
    const maxZoom = 200;

    function updateZoom(newZoom) {
        zoomLevel = Math.max(minZoom, Math.min(maxZoom, newZoom));
        const app = document.querySelector('.stApp');
        if (app) {
            app.style.transform = `scale(${zoomLevel / 100})`;

            // Show zoom indicator
            showZoomIndicator();

            // Update zoom controls if they exist
            const zoomLevelDisplay = document.querySelector('.zoom-level');
            if (zoomLevelDisplay) {
                zoomLevelDisplay.textContent = zoomLevel + '%';
            }
        }
    }

    function showZoomIndicator() {
        let indicator = document.querySelector('.zoom-indicator');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.className = 'zoom-indicator';
            document.body.appendChild(indicator);
        }
        indicator.textContent = `ズーム: ${zoomLevel}%`;
        indicator.style.display = 'block';

        // Hide after 2 seconds
        setTimeout(() => {
            indicator.style.display = 'none';
        }, 2000);
    }

    function createZoomControls() {
        // Check if controls already exist
        if (document.querySelector('.zoom-controls')) return;

        const controls = document.createElement('div');
        controls.className = 'zoom-controls';
        controls.innerHTML = `
            <button class="zoom-btn" onclick="zoomOut()">－</button>
            <span class="zoom-level">100%</span>
            <button class="zoom-btn" onclick="zoomIn()">＋</button>
            <button class="zoom-btn" onclick="resetZoom()">リセット</button>
        `;
        document.body.appendChild(controls);
    }

    // Global functions for buttons
    window.zoomIn = function() {
        updateZoom(zoomLevel + zoomStep);
    };

    window.zoomOut = function() {
        updateZoom(zoomLevel - zoomStep);
    };

    window.resetZoom = function() {
        updateZoom(100);
    };

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey || e.metaKey) {
            if (e.key === '+' || e.key === '=') {
                e.preventDefault();
                updateZoom(zoomLevel + zoomStep);
            } else if (e.key === '-' || e.key === '_') {
                e.preventDefault();
                updateZoom(zoomLevel - zoomStep);
            } else if (e.key === '0') {
                e.preventDefault();
                updateZoom(100);
            }
        }
    });

    // Mouse wheel zoom with Ctrl
    document.addEventListener('wheel', function(e) {
        if (e.ctrlKey || e.metaKey) {
            e.preventDefault();
            if (e.deltaY < 0) {
                updateZoom(zoomLevel + zoomStep);
            } else {
                updateZoom(zoomLevel - zoomStep);
            }
        }
    }, { passive: false });

    // Create controls when page loads
    setTimeout(createZoomControls, 500);

    // Re-create controls if they get removed (Streamlit reruns)
    const observer = new MutationObserver(function() {
        if (!document.querySelector('.zoom-controls')) {
            setTimeout(createZoomControls, 100);
        }
    });

    observer.observe(document.body, { childList: true, subtree: true });
})();
</script>
""", unsafe_allow_html=True)

# --- Helper Functions ---
def format_number_old(val, unit_divisor=1):
    if pd.isna(val): return "-"
    return f"{val/unit_divisor:,.0f}"

# --- Callbacks for Formula Mode ---
def f_update_op_from_margin():
    rev = st.session_state.inputs['revenue']
    margin = st.session_state.inputs['op_margin']
    st.session_state.inputs['op_profit'] = rev * margin

def f_update_margin_from_op():
    rev = st.session_state.inputs['revenue']
    profit = st.session_state.inputs['op_profit']
    if rev != 0:
        st.session_state.inputs['op_margin'] = profit / rev
    else:
        st.session_state.inputs['op_margin'] = 0.0

def f_update_ic_from_ratio():
    rev = st.session_state.inputs['revenue']
    ratio = st.session_state.inputs['ic_ratio']
    st.session_state.inputs['ic'] = rev * ratio

def f_update_ratio_from_ic():
    rev = st.session_state.inputs['revenue']
    ic = st.session_state.inputs['ic']
    if rev != 0:
        st.session_state.inputs['ic_ratio'] = ic / rev
    else:
        st.session_state.inputs['ic_ratio'] = 0.0

def f_update_from_revenue():
    rev = st.session_state.inputs['revenue']
    margin = st.session_state.inputs['op_margin']
    ratio = st.session_state.inputs['ic_ratio']

    st.session_state.inputs['op_profit'] = rev * margin
    st.session_state.inputs['ic'] = rev * ratio

# --- Callbacks for Bidirectional Adjustment (Table Mode Base Params) ---
def update_op_from_margin():
    rev = st.session_state.base_revenue
    margin = st.session_state.base_op_margin
    st.session_state.base_op_profit = rev * margin / 100.0

def update_margin_from_op():
    rev = st.session_state.base_revenue
    profit = st.session_state.base_op_profit
    if rev != 0:
        st.session_state.base_op_margin = (profit / rev) * 100.0
    else:
        st.session_state.base_op_margin = 0.0

def update_ic_from_ratio():
    rev = st.session_state.base_revenue
    ratio = st.session_state.base_ic_s_ratio
    st.session_state.base_invested_capital = rev * ratio / 100.0

def update_ratio_from_ic():
    rev = st.session_state.base_revenue
    ic = st.session_state.base_invested_capital
    if rev != 0:
        st.session_state.base_ic_s_ratio = (ic / rev) * 100.0
    else:
        st.session_state.base_ic_s_ratio = 0.0

def update_from_revenue():
    # Keep ratios constant, update amounts
    rev = st.session_state.base_revenue
    margin = st.session_state.base_op_margin
    ratio = st.session_state.base_ic_s_ratio
    
    st.session_state.base_op_profit = rev * margin / 100.0
    st.session_state.base_invested_capital = rev * ratio / 100.0

# --- Session State Initialization ---
if 'inputs' not in st.session_state:
    st.session_state.inputs = {
        'initial_year': '2025-03',
        'revenue': 100000000.0,
        'growth_rate': 0.05,  # 5% as 0.05
        'op_profit': 15000000.0,
        'op_margin': 0.15,  # 15% as 0.15
        'margin_change': 0.005,  # 0.5% as 0.005
        'ic': 7000000.0,
        'ic_ratio': 0.80,  # 80% as 0.80
        'ic_ratio_change': -0.01,  # -1% as -0.01
        'tax_rate': 0.30,  # 30% as 0.30
        'wacc': 0.08,  # 8% as 0.08
        'share_index': 1000000.0,
        'market_cap': 500000000.0,
        'market_cap_date': datetime.date(2025, 11, 15),
        'perpetual_growth': 0.02,  # 2% as 0.02
        'book_value_equity': 100000000.0
    }

if 'base_revenue' not in st.session_state: st.session_state.base_revenue = 1000.0
if 'base_op_profit' not in st.session_state: st.session_state.base_op_profit = 100.0
if 'base_op_margin' not in st.session_state: st.session_state.base_op_margin = 10.0
if 'base_invested_capital' not in st.session_state: st.session_state.base_invested_capital = 800.0
if 'base_ic_s_ratio' not in st.session_state: st.session_state.base_ic_s_ratio = 80.0

if 'current_scenario_name' not in st.session_state: st.session_state.current_scenario_name = "新規シナリオ (未保存)"

# --- Main Layout ---

# Header
st.markdown("""
    <div class="header-container">
        <div class="header-title">EVA年度別予測分析プラットフォーム</div>
        <div class="header-subtitle">J-Phoenix Research Inc. | Year-by-Year EVA Projection & Waterfall Analysis</div>
    </div>
""", unsafe_allow_html=True)

# Unit Selectors
st.markdown('<div class="unit-selector-box">💹 表示単位 (Display Unit)</div>', unsafe_allow_html=True)
display_unit = st.radio("Display Unit", ["円", "千円", "百万円", "億円"], horizontal=True, label_visibility="collapsed")

# Input is ALWAYS in 円 (base unit)
input_multiplier = 1
input_label = "円"

# Display Unit Logic
if display_unit == "円":
    unit_divisor = 1
    unit_label = "円"
elif display_unit == "千円":
    unit_divisor = 1000
    unit_label = "千円"
elif display_unit == "百万円":
    unit_divisor = 1000000
    unit_label = "百万円"
else:  # 億円
    unit_divisor = 100000000
    unit_label = "億円"

# --- Sidebar: Scenario Management ---
# @st.cache_resource
def get_db():
    db = ScenarioDatabase()
    # Register Terminology Mapping (Idempotent)
    try:
        db.add_terminology_mapping(1, "モデル (Model)", "scenario", "User-facing term for saved input sets")
        db.add_terminology_mapping(2, "モデル管理", "Scenario Management", "Sidebar section title")
        db.add_terminology_mapping(3, "モデル保存", "save_scenario", "Function name for saving")
    except Exception as e:
        print(f"Terminology mapping update failed (non-critical): {e}")
    return db

with st.sidebar:
    st.header("📂 モデル管理")

    # Decimal Places Selector
    st.markdown("### 🔢 小数点表示設定")
    decimal_places = st.selectbox(
        "小数点桁数 (Decimal Places)",
        options=[0, 1, 2, 3, 4],
        index=2,  # Default to 2 decimal places
        key="decimal_places",
        help="数値表示の小数点以下の桁数を選択してください"
    )
    st.markdown("---")

    # Initialize DB
    db = get_db()
    scenarios_df = db.list_scenarios()
    
    # 0. New Scenario (Reset)
    st.markdown("**🆕 新規モデル※**", unsafe_allow_html=True)
    reset_clicked = st.button("実行", type="primary", key="reset_button", use_container_width=True)
    st.caption("※すべてリセットされます。")
    
    if reset_clicked:
        # Reset Formula Mode Inputs (percentages as decimals)
        st.session_state.inputs = {
            'initial_year': '2025-03',
            'revenue': 0.0,
            'growth_rate': 0.0,  # 0% as 0.0
            'op_profit': 0.0,
            'op_margin': 0.0,  # 0% as 0.0
            'margin_change': 0.0,  # 0pt as 0.0
            'ic': 0.0,
            'ic_ratio': 0.0,  # 0% as 0.0
            'ic_ratio_change': 0.0,  # 0pt as 0.0
            'tax_rate': 0.0,  # 0% as 0.0
            'wacc': 0.0,  # 0% as 0.0
            'share_index': 0.0,
            'market_cap': 0.0,
            'market_cap_date': datetime.date.today(),
            'perpetual_growth': 0.0,  # 0% as 0.0
            'book_value_equity': 0.0
        }
        
        # Reset Base Parameters (Table Mode)
        st.session_state.base_revenue = 0.0
        st.session_state.base_op_profit = 0.0
        st.session_state.base_op_margin = 0.0
        st.session_state.base_invested_capital = 0.0
        st.session_state.base_ic_s_ratio = 0.0
        
        # Reset Additional Base Parameters
        st.session_state.base_book_value = 0.0
        st.session_state.base_market_cap = 0.0
        st.session_state.base_perpetual_growth = 0.0
        st.session_state.base_share_index = 0.0
        st.session_state.base_tax_rate = 0.0
        st.session_state.base_wacc = 0.0
        st.session_state.base_initial_year = "2025-03"
        st.session_state.base_market_cap_date = datetime.date.today()
        
        # Reset Table Data
        if 'table_data' in st.session_state:
            del st.session_state.table_data
            
        st.session_state.current_scenario_name = "新規モデル (未保存)"
        st.rerun()

    # 1. Save Scenario
    with st.expander("💾 モデル保存", expanded=False):
        with st.form("save_scenario_form", clear_on_submit=True):
            save_name = st.text_input("モデル名", placeholder="例: 楽観ケース2025", key="save_name_input")
            save_desc = st.text_area("説明 (任意)", placeholder="前提条件などのメモ", key="save_desc_input")
            
            submitted = st.form_submit_button("保存", type="primary")
            
            if submitted:
                if st.session_state.get("save_name_input"):
                    save_name = st.session_state.get("save_name_input")
                    # Append timestamp
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    final_save_name = f"{save_name}_{timestamp}"
                    
                    # Prepare data based on current mode
                    if st.session_state.input_mode == 'formula':
                        save_inputs = st.session_state.inputs.copy()
                    else:
                        # Table mode
                        save_inputs = {
                            'initial_year': st.session_state.inputs['initial_year'],
                            'table_data': st.session_state.table_data.copy(),
                            'base_params': {
                                'initial_year': st.session_state.inputs['initial_year'],
                                'tax_rate': st.session_state.inputs['tax_rate'],
                                'share_index': st.session_state.inputs['share_index'],
                                'market_cap': st.session_state.inputs['market_cap'],
                                'market_cap_date': st.session_state.inputs['market_cap_date'],
                                'perpetual_growth': st.session_state.inputs['perpetual_growth'],
                                'book_value_equity': st.session_state.inputs['book_value_equity']
                            }
                        }

                    dummy_results = {k: 0.0 for k in ['x1', 'x2', 'growth_value_total', 'x14', 'x15', 'x16']}
                    
                    try:
                        db.save_scenario(
                            name=final_save_name,
                            input_mode=st.session_state.input_mode,
                            inputs=save_inputs,
                            results=dummy_results,
                            description=save_desc
                        )
                        
                        st.session_state.current_scenario_name = final_save_name
                        st.toast(f"モデル '{final_save_name}' を保存しました", icon="✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"保存エラー: {e}")
                else:
                    st.warning("モデル名を入力してください")

    # 2. Load Scenario
    st.subheader("📂 モデル読込")
    
    if not scenarios_df.empty:
        scenario_options = {
            f"{row['scenario_id']}: {row['scenario_name']} ({row['input_mode']})": row['scenario_id'] 
            for idx, row in scenarios_df.iterrows()
        }
        
        selected_option = st.selectbox("モデル選択", options=list(scenario_options.keys()))
        selected_id = scenario_options[selected_option]
        
        if st.button("実行", type="primary", use_container_width=True, key="load_button"):
            loaded = db.load_scenario(selected_id)
            if loaded:
                # Update mode
                st.session_state.input_mode = loaded['scenario']['input_mode']
                
                # Update inputs
                if st.session_state.input_mode == 'formula':
                    # Update session_state.inputs with loaded values
                    st.session_state.inputs.update(loaded['inputs'])
                else:
                    # Table mode
                    # 1. Restore base parameters
                    base_params = loaded['inputs'].get('base_params', {})
                    st.session_state.inputs.update(base_params)
                    
                    # 2. Restore table data
                    ldf = loaded['inputs']['table_data']
                    
                    # Use helper to format table data
                    st.session_state.table_data = db.format_loaded_table_data(ldf)
                    
                st.session_state.current_scenario_name = loaded['scenario']['scenario_name']
                st.toast(f"モデル '{loaded['scenario']['scenario_name']}' を読み込みました", icon="📂")
                st.rerun()
    else:
        st.info("保存されたモデルはありません")

    # 3. Manage Scenarios
    with st.expander("🗑️ モデル削除※", expanded=False):
        if not scenarios_df.empty:
            scenarios_to_delete = st.multiselect(
                "削除するモデルを選択 (複数可)", 
                options=list(scenario_options.keys()), 
                key="delete_select"
            )
            
            if scenarios_to_delete:
                delete_ids = [scenario_options[name] for name in scenarios_to_delete]
                
                if st.button("削除実行", type="secondary", key="delete_button"):
                    try:
                        # Use SQL batch operation instead of Python loop
                        db.delete_scenarios_batch(delete_ids)
                        st.toast(f"{len(delete_ids)}件のモデルを削除しました", icon="🗑️")
                        st.rerun()
                    except Exception as e:
                        st.error(f"削除エラー: {e}")
            st.caption("※削除されたモデルはアーカイブに保存されます。")
        else:
            st.info("削除できるモデルはありません")

    # 4. Restore Scenarios
    with st.expander("♻️ モデル復活", expanded=False):
        archived_df = db.get_archived_scenarios()
        if not archived_df.empty:
            # Create options dictionary {name: id}
            archived_options = {
                f"{row['scenario_name']} ({row['updated_at'].strftime('%Y-%m-%d %H:%M')})": row['id'] 
                for _, row in archived_df.iterrows()
            }
            
            scenarios_to_restore = st.multiselect(
                "復活するモデルを選択 (複数可)", 
                options=list(archived_options.keys()), 
                key="restore_select"
            )
            
            if scenarios_to_restore:
                restore_ids = [archived_options[name] for name in scenarios_to_restore]
                
                if st.button("復活実行", type="primary", key="restore_button"):
                    try:
                        db.restore_scenarios_batch(restore_ids)
                        st.toast(f"{len(restore_ids)}件のモデルを復活しました", icon="♻️")
                        st.rerun()
                    except Exception as e:
                        st.error(f"復活エラー: {e}")
        else:
            st.info("削除されたモデルはありません")

# Create Tabs
st.markdown(f"### 📂 現在のモデル: **{st.session_state.get('current_scenario_name', '新規モデル (未保存)')}**", unsafe_allow_html=True)
tab_analysis, tab_comparison, tab_ai = st.tabs(["📊 単独分析 (Analysis)", "⚖️ モデル比較 (Comparison)", "🤖 AI分析 (Analysis)"])

with tab_analysis:
    # Input Mode Selector with Calculator
    col_mode, col_calc = st.columns([4, 1])

    with col_mode:
        st.markdown('<div class="section-title">📝 入力モード選択</div>', unsafe_allow_html=True)
        input_mode = st.radio(
            "入力方式を選択してください",
            options=['formula', 'table'],
            format_func=lambda x: '📊 数式モード (成長率ベース)' if x == 'formula' else '📋 テーブルモード (年度別直接入力)',
            horizontal=True,
            key='input_mode'
        )

    with col_calc:
        st.markdown('<div class="section-title">🧮 計算ツール</div>', unsafe_allow_html=True)

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            # Calculator popup button
            if st.button("🧮 電卓", key="open_calculator", use_container_width=True, help="電卓を開く"):
                st.session_state['show_calculator'] = True

        with col_btn2:
            # Excel calc button
            if st.button("📊 Excel計算", key="open_excel_calc", use_container_width=True, help="Excel風計算"):
                st.session_state['show_excel_calc'] = not st.session_state.get('show_excel_calc', False)

    # Calculator Popup Dialog
    if st.session_state.get('show_calculator', False):
        @st.dialog("🧮 電卓 (Calculator)", width="large")
        def calculator_dialog():
            st.markdown("### 計算結果をコピーして入力フィールドに貼り付けできます")

            # Render calculator
            result = render_calculator()

            # Show current result
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**現在の値:** {result}")
            with col2:
                if st.button("❌ 閉じる", use_container_width=True):
                    st.session_state['show_calculator'] = False
                    st.rerun()

            # Copy instruction
            st.caption("💡 ヒント: 「コピー」ボタンをクリックして、計算結果をクリップボードにコピーできます。")
            st.caption("💡 Tip: Press 'Copy' button to copy the result to clipboard.")

        calculator_dialog()

    # Excel-like Calculation Section
    if st.session_state.get('show_excel_calc', False):
        st.markdown("---")
        with st.container():
            st.markdown("### 📊 Excel風計算 (Excel-like Calculations)")
            st.info("💡 数式を入力してEnterキーで計算。例: (1000/200)*15 | 最大値: 1,000兆")

            # Use the decimal places setting from sidebar
            decimal_places = st.session_state.get('decimal_places', 2)

            # Render the multi-calculation section
            render_multi_calc_section(
                section_key="main_calc",
                max_rows=20,
                decimal_places=decimal_places
            )

    st.markdown("---")
    
    # Conditional Input Forms
    if input_mode == 'formula':
        # FORMULA MODE - Interactive
        st.markdown('<div class="section-title">📝 分析パラメーター入力 (15項目)</div>', unsafe_allow_html=True)
        
        # Grid Layout
        c1, c2, c3 = st.columns(3)
        
        with c1:
            st.session_state.inputs['initial_year'] = st.text_input("1. 直前開示年度 (YYYY-MM)", value=st.session_state.inputs['initial_year'])
            st.caption("例: 2025-03")

            # Calculate 会社計画年度 (直前開示年度 + 1 year)
            try:
                from datetime import datetime
                from dateutil.relativedelta import relativedelta
                initial_date = datetime.strptime(st.session_state.inputs['initial_year'], "%Y-%m")
                company_plan_date = initial_date + relativedelta(years=1)
                company_plan_year = company_plan_date.strftime("%Y-%m")
            except:
                company_plan_year = st.session_state.inputs['initial_year']

            # Revenue -> Updates OP and IC
            displayed_revenue = st.number_input(
                f"2. 会社計画売上高（円）FY{company_plan_year}",
                value=math.floor(st.session_state.inputs['revenue'] / input_multiplier),
                step=1, format="%d",
                key="f_revenue"
            )
            actual_value_in_display_unit = (displayed_revenue * input_multiplier) / unit_divisor
            st.caption(f"= {format_number(actual_value_in_display_unit, decimal_places)} {unit_label}")
            st.session_state.inputs['revenue'] = displayed_revenue * input_multiplier
            # Trigger updates
            f_update_from_revenue()

            # Growth rate: input 0.05, display as "5%"
            displayed_growth = st.number_input("3. 平均売上高成長率", value=st.session_state.inputs['growth_rate'], step=0.01)
            st.session_state.inputs['growth_rate'] = displayed_growth
            st.caption(f"= {format_as_percentage(displayed_growth, 2)}")
            
            # OP -> Updates Margin
            displayed_op = st.number_input(
                f"4. 会社計画営業利益（円）FY{company_plan_year}",
                value=math.floor(st.session_state.inputs['op_profit'] / input_multiplier),
                step=1, format="%d",
                key="f_op_profit"
            )
            actual_op_in_display_unit = (displayed_op * input_multiplier) / unit_divisor
            st.caption(f"= {format_number(actual_op_in_display_unit, decimal_places)} {unit_label}")
            st.session_state.inputs['op_profit'] = displayed_op * input_multiplier
            f_update_margin_from_op()

            # Display calculated operating margin (read-only)
            calculated_margin_pct = st.session_state.inputs['op_margin'] * 100.0
            st.markdown(f"**営業利益率 (自動計算):** `{calculated_margin_pct:.2f}%`")

            # Margin change: input 0.005, display as "0.5pt"
            displayed_margin_chg = st.number_input("5. 営業利益率変化 (pt/年)", value=st.session_state.inputs['margin_change'], step=0.001)
            st.session_state.inputs['margin_change'] = displayed_margin_chg
            st.caption(f"= {format_as_percentage(displayed_margin_chg, 2)}/年")

        with c2:
            # IC -> Updates Ratio
            displayed_ic = st.number_input(
                f"6. 期首投下資本 ({input_label})",
                value=math.floor(st.session_state.inputs['ic'] / input_multiplier),
                step=1, format="%d",
                key="f_ic"
            )
            actual_ic_in_display_unit = (displayed_ic * input_multiplier) / unit_divisor
            st.caption(f"= {format_number(actual_ic_in_display_unit, decimal_places)} {unit_label}")
            st.session_state.inputs['ic'] = displayed_ic * input_multiplier
            f_update_ratio_from_ic()
            
            # Ratio -> Updates IC
            displayed_ic_ratio = st.number_input(
                "7. IC/S比率",
                value=st.session_state.inputs['ic_ratio'],
                step=0.01,
                key="f_ic_ratio",
                on_change=f_update_ic_from_ratio
            )
            st.session_state.inputs['ic_ratio'] = displayed_ic_ratio
            st.caption(f"= {format_as_percentage(displayed_ic_ratio, 2)}")

            # Display calculated IC/S ratio (read-only) based on IC / Revenue
            calculated_ic_ratio_value = st.session_state.inputs['ic_ratio']
            st.markdown(f"**IC/S比率 (自動計算):** `{format_as_percentage(calculated_ic_ratio_value, 2)}`")

            # IC/S ratio change
            displayed_ic_ratio_chg = st.number_input("8. IC/S比率変化 (pt/年)", value=st.session_state.inputs['ic_ratio_change'], step=0.001)
            st.session_state.inputs['ic_ratio_change'] = displayed_ic_ratio_chg
            st.caption(f"= {format_as_percentage(displayed_ic_ratio_chg, 2)}/年")

            # Tax rate
            displayed_tax = st.number_input("9. 実効税率", value=st.session_state.inputs['tax_rate'], step=0.01)
            st.session_state.inputs['tax_rate'] = displayed_tax
            st.caption(f"= {format_as_percentage(displayed_tax, 2)}")

            # WACC Input (Direct)
            displayed_wacc = st.number_input("10. WACC", value=st.session_state.inputs['wacc'], step=0.01)
            st.session_state.inputs['wacc'] = displayed_wacc
            st.caption(f"= {format_as_percentage(displayed_wacc, 2)}")

        with c3:
            displayed_share_index = st.number_input(f"11. 発行済株式数 (株)", value=math.floor(st.session_state.inputs['share_index'] / input_multiplier), step=1, format="%d")
            st.caption(f"= {format_number(displayed_share_index, 0)} 株")
            st.session_state.inputs['share_index'] = displayed_share_index * input_multiplier

            displayed_market_cap = st.number_input(f"12. 時価総額 ({input_label})", value=math.floor(st.session_state.inputs['market_cap'] / input_multiplier), step=1, format="%d")
            actual_market_cap_in_display_unit = (displayed_market_cap * input_multiplier) / unit_divisor
            st.caption(f"= {format_number(actual_market_cap_in_display_unit, decimal_places)} {unit_label}")
            st.session_state.inputs['market_cap'] = displayed_market_cap * input_multiplier
            
            st.session_state.inputs['market_cap_date'] = st.date_input("13. 時価総額計測日", value=st.session_state.inputs['market_cap_date'])

            # Perpetual growth rate
            displayed_perp_growth = st.number_input("14. 永久成長率", value=st.session_state.inputs['perpetual_growth'], step=0.01)
            st.session_state.inputs['perpetual_growth'] = displayed_perp_growth
            st.caption(f"= {format_as_percentage(displayed_perp_growth, 2)}")

            displayed_book_value = st.number_input(f"15. 株主資本簿価 ({input_label})", value=math.floor(st.session_state.inputs['book_value_equity'] / input_multiplier), step=1, format="%d")
            actual_book_value_in_display_unit = (displayed_book_value * input_multiplier) / unit_divisor
            st.caption(f"= {format_number(actual_book_value_in_display_unit, decimal_places)} {unit_label}")
            st.session_state.inputs['book_value_equity'] = displayed_book_value * input_multiplier

        st.markdown("---")
        # Auto-calculate is implied by interactivity, but we can have a button to force refresh/scroll
        # submitted = st.form_submit_button("🔄 計算実行", type="primary") # Removed form
        
        # We'll use a flag to trigger calculation
        submitted = True # Always calculate in formula mode (reactive)
    
    else:
        # TABLE MODE - Excel-like year-by-year input
        st.markdown('<div class="section-title">📋 年度別データ入力 (Excelライク)</div>', unsafe_allow_html=True)
        
        st.info("💡 テーブルを直接編集して、年度ごとの値を入力してください。売上高は百万円単位、その他は%で入力します。")
        
        # --- Base Parameters ---
        st.markdown("### 1. 基礎パラメータ設定 (Base Parameters)")
        
        col1, col2 = st.columns(2)
        
        with col1:
            base_initial_year = st.text_input("初回年度 (Initial Year)", value="2025-03", key="base_initial_year")
            
            displayed_book_value = st.number_input(f"株主資本簿価 ({input_label})", value=math.floor(st.session_state.get('base_book_value', 1000.0) / input_multiplier), step=1, format="%d", key="base_book_value_display")
            st.session_state.base_book_value = displayed_book_value * input_multiplier
            
            displayed_market_cap = st.number_input(f"時価総額 ({input_label})", value=math.floor(st.session_state.get('base_market_cap', 2000.0) / input_multiplier), step=1, format="%d", key="base_market_cap_display")
            st.session_state.base_market_cap = displayed_market_cap * input_multiplier
            
            base_market_cap_date = st.date_input("時価総額基準日", value=datetime.date(2024, 11, 28), key="base_market_cap_date")

        with col2:
            displayed_revenue = st.number_input(f"初期売上高 ({input_label})", value=math.floor(st.session_state.get('base_revenue', 0.0) / input_multiplier), step=1, format="%d", key="base_revenue_display")
            st.session_state.base_revenue = displayed_revenue * input_multiplier
            update_from_revenue()
            
            displayed_op_profit = st.number_input(f"初期営業利益 ({input_label})", value=math.floor(st.session_state.get('base_op_profit', 0.0) / input_multiplier), step=1, format="%d", key="base_op_profit_display")
            st.session_state.base_op_profit = displayed_op_profit * input_multiplier
            update_margin_from_op()
            
            base_op_margin = st.number_input("初期営業利益率", key="base_op_margin", step=0.01, on_change=update_op_from_margin)
            st.caption(f"= {format_as_percentage(st.session_state.get('base_op_margin', 0), 2)}")

            displayed_ic = st.number_input(f"初期投下資本 ({input_label})", value=math.floor(st.session_state.get('base_invested_capital', 0.0) / input_multiplier), step=1, format="%d", key="base_invested_capital_display")
            st.session_state.base_invested_capital = displayed_ic * input_multiplier
            update_ratio_from_ic()

            base_ic_s_ratio = st.number_input("初期IC/S比率", key="base_ic_s_ratio", step=0.01, on_change=update_ic_from_ratio)
            st.caption(f"= {format_as_percentage(st.session_state.get('base_ic_s_ratio', 0), 2)}")

            base_perpetual_growth = st.number_input("永久成長率", value=0.01, step=0.01, key="base_perpetual_growth")
            st.caption(f"= {format_as_percentage(st.session_state.get('base_perpetual_growth', 0), 2)}")

            displayed_share_index = st.number_input(f"発行済株式数 ({input_label})", value=math.floor(st.session_state.get('base_share_index', 100.0) / input_multiplier), step=1, format="%d", key="base_share_index_display")
            st.session_state.base_share_index = displayed_share_index * input_multiplier

            base_tax_rate = st.number_input("実効税率", value=0.30, step=0.01, key="base_tax_rate")
            st.caption(f"= {format_as_percentage(st.session_state.get('base_tax_rate', 0), 2)}")
            base_wacc = st.number_input("WACC", value=0.06, step=0.01, key="base_wacc")
            st.caption(f"= {format_as_percentage(st.session_state.get('base_wacc', 0), 2)}")

        # --- Table Input Settings ---
        st.markdown("### 2. 入力モード設定 (Input Mode)")
        c_mode1, c_mode2 = st.columns(2)
        with c_mode1:
            profit_input_mode = st.radio(
                "利益入力モード (Profit Input Mode)",
                ["営業利益率 (%)", "営業利益 (百万円)"],
                horizontal=True
            )
        with c_mode2:
            ic_input_mode = st.radio(
                "投下資本入力モード (IC Input Mode)",
                ["IC/S比率 (%)", "投下資本 (百万円)"],
                horizontal=True
            )

        # --- Data Table Initialization ---
        # Check if table_data needs initialization or reset (if schema mismatch)
        need_init = 'table_data' not in st.session_state
        if not need_init:
            if '年度' not in st.session_state.table_data.columns:
                need_init = True
                st.warning("データ構造が更新されたため、テーブルをリセットしました。")

        if need_init:
            # Initialize with default values (11 years: Year 0 to Year 10)
            # Year 0 = Base Year
            
            years = []
            start_year_str = base_initial_year
            try:
                sy, sm = map(int, start_year_str.split('-'))
            except:
                sy, sm = 2025, 3
                
            data = []
            for i in range(11):
                y_label = f"FY{sy + i}.{str(sm).zfill(2)}"
                
                # Default values
                rev = st.session_state.base_revenue # Constant revenue for simplicity
                
                if profit_input_mode == "営業利益率 (%)":
                    profit_val = base_op_margin # Constant margin
                else:
                    profit_val = st.session_state.base_op_profit # Constant profit
                
                # IC Value
                if ic_input_mode == "IC/S比率 (%)":
                    ic_val = base_ic_s_ratio
                else:
                    ic_val = st.session_state.base_invested_capital
                
                row = {
                    "年度": y_label,
                    "売上高 (百万円)": rev,
                    profit_input_mode: profit_val,
                    ic_input_mode: ic_val,
                }
                data.append(row)
                
            st.session_state.table_data = pd.DataFrame(data)
        
        # Check if input mode changed and update columns if necessary
        current_cols = st.session_state.table_data.columns.tolist()
        has_margin = "営業利益率 (%)" in current_cols
        has_amount = "営業利益 (百万円)" in current_cols
        
        if profit_input_mode == "営業利益率 (%)" and has_amount:
            # Switch Amount -> Margin
            st.session_state.table_data["営業利益率 (%)"] = base_op_margin
            st.session_state.table_data = st.session_state.table_data.drop(columns=["営業利益 (百万円)"])
            
        elif profit_input_mode == "営業利益 (百万円)" and has_margin:
            # Switch Margin -> Amount
            try:
                st.session_state.table_data["営業利益 (百万円)"] = st.session_state.table_data["売上高 (百万円)"] * st.session_state.table_data["営業利益率 (%)"] / 100.0
            except:
                st.session_state.table_data["営業利益 (百万円)"] = st.session_state.base_op_profit
                
            st.session_state.table_data = st.session_state.table_data.drop(columns=["営業利益率 (%)"])
            
        # Check IC input mode
        has_ic_ratio = "IC/S比率 (%)" in current_cols
        has_ic_amount = "投下資本 (百万円)" in current_cols
        
        if ic_input_mode == "IC/S比率 (%)" and has_ic_amount:
            # Switch Amount -> Ratio
            # Ratio = IC / Revenue * 100
            try:
                st.session_state.table_data["IC/S比率 (%)"] = (st.session_state.table_data["投下資本 (百万円)"] / st.session_state.table_data["売上高 (百万円)"]) * 100.0
                # Handle division by zero or NaN
                st.session_state.table_data["IC/S比率 (%)"] = st.session_state.table_data["IC/S比率 (%)"].fillna(0.0)
            except:
                st.session_state.table_data["IC/S比率 (%)"] = 80.0
            st.session_state.table_data = st.session_state.table_data.drop(columns=["投下資本 (百万円)"])
            
        elif ic_input_mode == "投下資本 (百万円)" and has_ic_ratio:
            # Switch Ratio -> Amount
            # Amount = Revenue * Ratio / 100
            try:
                st.session_state.table_data["投下資本 (百万円)"] = st.session_state.table_data["売上高 (百万円)"] * st.session_state.table_data["IC/S比率 (%)"] / 100.0
            except:
                st.session_state.table_data["投下資本 (百万円)"] = st.session_state.base_revenue * 0.8
            st.session_state.table_data = st.session_state.table_data.drop(columns=["IC/S比率 (%)"])
        
        # Ensure correct column order (No WACC column)
        desired_cols = ["年度", "売上高 (百万円)", profit_input_mode, ic_input_mode]
        # Filter to available columns just in case
        available_cols = [c for c in desired_cols if c in st.session_state.table_data.columns]
        st.session_state.table_data = st.session_state.table_data[available_cols]
        
        st.markdown("---")
        
        # Editable Table (Transposed: Parameters as rows, Years as columns)
        st.markdown("**📊 年度別予測データ (11年間)**")
        
        # Transpose for display: Rows=Parameters, Columns=Years
        # 1. Set '年度' as index
        df_display = st.session_state.table_data.set_index('年度').T
        
        # 2. Reset index to make '年度' the columns and parameters the index
        df_display.index.name = "項目"
        df_display = df_display.reset_index()
        
        # Configure columns for data editor
        # First column is '項目' (read-only text)
        column_config = {
            "項目": st.column_config.TextColumn("項目", disabled=True, width="medium"),
        }
        
        # Add config for year columns (all other columns)
        # They should be number columns
        for col in df_display.columns:
            if col != "項目":
                column_config[col] = st.column_config.NumberColumn(col, required=True)
        
        edited_table = st.data_editor(
            df_display,
            use_container_width=True,
            num_rows="fixed",
            column_config=column_config,
            hide_index=True,
            key='table_editor'
        )
        
        # Update session state with edited data (Transpose back)
        # Current: Columns=['項目', 'FY...', ...], Rows=Parameters
        # Target: Columns=['年度', '売上高...', ...], Rows=Years
        
        # 1. Set '項目' as index
        df_transposed_back = edited_table.set_index('項目').T
        
        # 2. Reset index to get '年度' back as a column
        df_transposed_back.index.name = '年度'
        df_transposed_back = df_transposed_back.reset_index()
        
        # 3. Ensure numeric types for value columns
        cols_to_numeric = [c for c in df_transposed_back.columns if c != '年度']
        for c in cols_to_numeric:
            df_transposed_back[c] = pd.to_numeric(df_transposed_back[c])
            
        st.session_state.table_data = df_transposed_back
        
        # --- Bulk Edit Tools ---
        with st.expander("🛠️ 一括編集ツール (Bulk Edit Tools)", expanded=False):
            st.markdown("##### 指定したパターンのデータを一括生成します")
            
            with st.form("bulk_edit_form"):
                c1, c2, c3 = st.columns(3)
                
                with c1:
                    # Target Parameter
                    # Get parameter names from columns (excluding '年度')
                    param_options = [c for c in st.session_state.table_data.columns if c != '年度']
                    target_param = st.selectbox("対象項目", options=param_options)
                    
                    # Pattern Selection
                    pattern = st.selectbox("生成パターン", ["一定 (Constant)", "線形成長 (Linear Growth)", "CAGR (Compound Growth)"])
                
                with c2:
                    # Inputs based on pattern
                    initial_val = st.number_input("初期値 / 基準値", value=0.0, step=0.1, format="%.2f")
                    
                    growth_val = 0.0
                    cagr_val = 0.0
                    
                    if pattern == "線形成長 (Linear Growth)":
                        growth_val = st.number_input("年間変化量 (+/-)", value=0.0, step=0.1, format="%.2f")
                    elif pattern == "CAGR (Compound Growth)":
                        cagr_val = st.number_input("年平均成長率 (CAGR %)", value=0.0, step=0.1, format="%.2f")
                
                with c3:
                    # Range Selection
                    # Get year labels from the '年度' column
                    year_labels = st.session_state.table_data['年度'].tolist()
                    start_year = st.selectbox("開始年度", options=year_labels, index=0)
                    end_year = st.selectbox("終了年度", options=year_labels, index=len(year_labels)-1)
                
                apply_btn = st.form_submit_button("適用 (Apply)", type="primary")
                
                if apply_btn:
                    # Logic to update table_data (Rows=Years structure)
                    
                    # 1. Identify rows to update
                    try:
                        start_idx = year_labels.index(start_year)
                        end_idx = year_labels.index(end_year)
                        
                        if start_idx > end_idx:
                            st.error("開始年度は終了年度より前である必要があります")
                        else:
                            # 2. Generate values and update
                            
                            # We need to update the dataframe in session_state
                            # Note: st.data_editor updates session_state.table_data automatically on interaction,
                            # but here we are programmatically updating it.
                            
                            for i in range(len(year_labels)):
                                # Only update if within range
                                if i >= start_idx and i <= end_idx:
                                    
                                    # Calculate value based on pattern
                                    steps_from_start = i - start_idx
                                    
                                    if pattern == "一定 (Constant)":
                                        val = initial_val
                                    elif pattern == "線形成長 (Linear Growth)":
                                        val = initial_val + (growth_val * steps_from_start)
                                    elif pattern == "CAGR (Compound Growth)":
                                        val = initial_val * ((1 + cagr_val / 100.0) ** steps_from_start)
                                    
                                    # Update DataFrame
                                    # Use .at[index, column]
                                    st.session_state.table_data.at[i, target_param] = val
                            
                            st.success(f"{target_param} のデータを更新しました")
                            st.rerun()
                            
                    except ValueError:
                        st.error("年度の指定が不正です")

        st.markdown("---")
        submitted = st.button("🔄 計算実行", type="primary", key='table_submit')
    
    st.markdown('</div>', unsafe_allow_html=True) # End Input Container
    
    # --- WACC Decomposed Section ---
    with st.expander("⚙️ WACC詳細計算 (分解入力モード)"):
        st.info("ここで計算したWACCを上の「10. WACC」に反映できます。")
        
        wc1, wc2 = st.columns(2)
        with wc1:
            st.subheader("VI (Volatility Index)")
            vi_val = st.number_input("自社VI", value=0.800, step=0.001)
            vi_w = st.number_input("自社ウェート", value=10, step=1)
            # Simplified for MVP: Just taking one main input, but logic supports list
            
        with wc2:
            st.subheader("COR (Correlation)")
            cor_val = st.number_input("自社COR", value=0.750, step=0.001)
            cor_w = st.number_input("自社CORウェート", value=10, step=1)
    
        st.subheader("マーケットデータ")
        mc1, mc2, mc3 = st.columns(3)
        with mc1:
            w_debt = st.number_input("有利子負債 (円)", value=2000000000.0, step=1000000.0, format="%.0f")
        with mc2:
            w_rp = st.number_input("リスクプレミアム", value=0.06, step=0.01, format="%.4f")
            st.caption("入力例: 6% → 0.06")
        with mc3:
            w_rfr = st.number_input("リスクフリーレート", value=0.01, step=0.01, format="%.4f")
            st.caption("入力例: 1% → 0.01")

        if st.button("WACC計算 & 反映"):
            # Calculate WACC
            model = FinancialModel()
            wacc_res = model.calculate_wacc({
                'vi_items': [{'val': vi_val, 'weight': vi_w}],
                'cor_items': [{'val': cor_val, 'weight': cor_w}],
                'wacc_market_cap': st.session_state.inputs['market_cap'],
                'wacc_debt': w_debt,
                'tax_rate': st.session_state.inputs['tax_rate'],  # Already decimal
                'risk_premium': w_rp,  # Already decimal
                'risk_free_rate': w_rfr  # Already decimal
            })

            new_wacc = wacc_res['wacc']  # Keep as decimal
            st.session_state.inputs['wacc'] = new_wacc
            st.success(f"WACCが計算されました: {new_wacc*100:.2f}% (再計算を実行してください)")
            # Note: In Streamlit, we might need to rerun to update the form value visually if it's inside a form.
            # Since it's inside session_state, it should update on next render.
    
    # --- Methodology Accordions ---
    with st.expander("📈 計算ロジック解説"):
        st.markdown("""
        #### 売上高計算
        `売上高(t) = 売上高(t-1) * (1 + 年間成長率)`
        
        #### NOPAT
        `NOPAT = 営業利益 * (1 - 実効税率)`
        
        #### 投下資本 (IC)
        `投下資本 = 売上高 * IC/S比率`
        
        #### EVA
        `EVA = NOPAT - (投下資本 * WACC)`
        """)
    
    # --- Calculation & Results ---
    # --- Calculation Logic ---
    if submitted:
        # Transform Transposed Table back to Original Format for Calculation
        if input_mode == 'table':
            # Current: Columns=['項目', 'FY...', ...], Rows=Parameters
            # Target: Columns=['年度', '売上高...', ...], Rows=Years
            
            df_input = st.session_state.table_data.set_index('項目').T.reset_index()
            df_input.columns.name = None
            df_input = df_input.rename(columns={'index': '年度'})
            
            # Ensure columns are numeric
            cols_to_numeric = ['売上高 (百万円)']
            if 'NOPAT率 (%)' in df_input.columns: cols_to_numeric.append('NOPAT率 (%)')
            if 'IC/S比率 (%)' in df_input.columns: cols_to_numeric.append('IC/S比率 (%)')
            if 'WACC (%)' in df_input.columns: cols_to_numeric.append('WACC (%)')
            if '営業利益率 (%)' in df_input.columns: cols_to_numeric.append('営業利益率 (%)')
            if '営業利益 (百万円)' in df_input.columns: cols_to_numeric.append('営業利益 (百万円)')
            if '投下資本 (百万円)' in df_input.columns: cols_to_numeric.append('投下資本 (百万円)')
            
            for c in cols_to_numeric:
                if c in df_input.columns:
                    df_input[c] = pd.to_numeric(df_input[c])
            
            df_val = df_input
            errors = []
            if (df_val['売上高 (百万円)'] < 0).any():
                errors.append("売上高に負の値が含まれています。")
            # WACC check moved to base params or handled in calc
            if base_wacc <= 0:
                errors.append("WACCは0より大きい必要があります。")
            
            if errors:
                for e in errors:
                    st.error(e)
                st.stop()
        
        model = FinancialModel()
        
        if input_mode == 'formula':
            # FORMULA MODE - Use existing calculation method
            calc_inputs = st.session_state.inputs.copy()
            # Percentages are already stored as decimals (0.05 for 5%)
            calc_inputs['growthRate'] = calc_inputs['growth_rate']
            calc_inputs['marginChange'] = calc_inputs['margin_change']
            calc_inputs['icRatio'] = calc_inputs['ic_ratio']
            calc_inputs['icRatioChange'] = calc_inputs['ic_ratio_change']
            calc_inputs['taxRate'] = calc_inputs['tax_rate']
            calc_inputs['wacc'] = calc_inputs['wacc']
            calc_inputs['perpetualGrowth'] = calc_inputs['perpetual_growth']
            
            # Map keys to match calculations.py expectation
            calc_inputs['year'] = calc_inputs['initial_year']
            calc_inputs['revenue'] = calc_inputs['revenue']
            calc_inputs['opProfit'] = calc_inputs['op_profit']
            calc_inputs['ic'] = calc_inputs['ic']
            calc_inputs['shareIndex'] = calc_inputs['share_index']
            calc_inputs['marketCap'] = calc_inputs['market_cap']
            calc_inputs['marketCapDate'] = str(calc_inputs['market_cap_date'])
            calc_inputs['bookValueEquity'] = calc_inputs['book_value_equity']
            
            df, summary = model.calculate(calc_inputs)
            year_str = calc_inputs['year']
            market_cap_date_str = str(calc_inputs['market_cap_date'])
            title_year = calc_inputs['year']
        
        else:
            # TABLE MODE - Use table-based calculation method
            base_inputs = {
                'initial_year': base_initial_year,
                'book_value_equity': base_book_value,
                'market_cap': base_market_cap,
                'market_cap_date': str(base_market_cap_date),
                'perpetual_growth': base_perpetual_growth,  # Already decimal
                'share_index': base_share_index,
                'tax_rate': base_tax_rate,  # Already decimal
                'base_wacc': base_wacc,  # Already decimal
                'profit_input_mode': profit_input_mode,
                'ic_input_mode': ic_input_mode
            }
            
            df, summary = model.calculate_from_table(df_val, base_inputs)
            year_str = base_initial_year
            market_cap_date_str = str(base_inputs['market_cap_date'])
            title_year = base_initial_year
            
        # Store results in session state
        st.session_state.calc_results = {
            'df': df,
            'summary': summary,
            'year_str': year_str,
            'input_mode': input_mode,
            'market_cap_date_str': market_cap_date_str,
            'title_year': title_year
        }
        st.session_state.calculated = True

    # --- Results Display ---
    if st.session_state.get('calculated', False):
        # Retrieve results
        res = st.session_state.calc_results
        df = res['df']
        summary = res['summary']
        year_str = res['year_str']
        market_cap_date_str = res['market_cap_date_str']
        title_year = res['title_year']
        
        st.markdown(f"### 📈 企業価値分析結果 (単位: {unit_label})")
        
        # Summary Cards
        # Layout: X1 + X2 + Growth = X14 + Gap = X16
        # Columns: Card, Sym, Card, Sym, Card, Sym, Card, Sym, Card, Sym, Card
        # Ratios:  3,    1,   3,    1,   3,    1,   3,    1,   3,    1,   3
        
        cols = st.columns([3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3])
        
        def symbol_html(symbol):
            return f"""
            <div class="math-symbol">
                {symbol}
            </div>
            """

        def card_html(label, value, css_class):
            return f"""
            <div class="metric-card {css_class}">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{format_number_old(value, unit_divisor)}</div>
                <div class="metric-unit">{unit_label}</div>
            </div>
            """
        
        # 1. Book Value (X1) - MUST be at cols[0] per UI_GUIDELINES.md
        cols[0].markdown(card_html("株主資本簿価 (X1)", summary['x1'], "card-x1"), unsafe_allow_html=True)
        
        # +
        cols[1].markdown(symbol_html("+"), unsafe_allow_html=True)
        
        # 2. Excess Profit (X2)
        cols[2].markdown(card_html("超過利潤価値 (X2)", summary['x2'], "card-x2"), unsafe_allow_html=True)
        
        # +
        cols[3].markdown(symbol_html("+"), unsafe_allow_html=True)
        
        # 3. Growth Value (X3-X12)
        cols[4].markdown(card_html("成長価値 (X3-X12)", summary['growth_value_total'], "card-growth"), unsafe_allow_html=True)
        
        # =
        cols[5].markdown(symbol_html("="), unsafe_allow_html=True)
        
        # 4. Shareholder Value (X14)
        cols[6].markdown(card_html("株主価値 (X14)", summary['x14'], "card-x14"), unsafe_allow_html=True)
        
        # +
        cols[7].markdown(symbol_html("+"), unsafe_allow_html=True)
        
        # 5. Gap (X15)
        cols[8].markdown(card_html("ギャップ (X15)", summary['x15'], "card-x15"), unsafe_allow_html=True)
        
        # =
        cols[9].markdown(symbol_html("="), unsafe_allow_html=True)
        
        # 6. Market Cap (X16)
        cols[10].markdown(card_html("時価総額 (X16)", summary['x16'], "card-x16"), unsafe_allow_html=True)
    
        # Waterfall Chart - Cumulative/Stacked Style
        st.markdown("### 📊 企業価値構成 (Waterfall Chart)")
        
        # Build cumulative waterfall data
        traces = []
        
        # Parse fiscal year
        year_parts = year_str.split('-')
        fiscal_year = int(year_parts[0])
        fiscal_month = year_parts[1].zfill(2)
        
        # Track cumulative total
        cumulative = 0
        
        # X1: Book Value (base)
        x1_val = summary['x1'] / unit_divisor
        traces.append(go.Bar(
            x=[f"X1:株主資本簿価<br>FY{fiscal_year}.{fiscal_month}"],
            y=[x1_val],
            base=[0],
            marker={'color': '#1f4788', 'line': {'width': 0}},
            text=[f"{x1_val:,.0f}"],
            textposition='outside',
            textfont={'size': 13, 'color': '#333'},
            hovertemplate='<b>X1: 株主資本簿価</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False
        ))
        cumulative = x1_val
        
        # X2: Excess Profit Value (stacked on X1) - Show next year (2026.03)
        x2_val = summary['x2'] / unit_divisor
        traces.append(go.Bar(
            x=[f"X2:超過利潤価値<br>FY{fiscal_year + 1}.{fiscal_month}"],
            y=[x2_val],
            base=[cumulative],
            marker={'color': '#28a745', 'line': {'width': 0}},
            text=[f"{x2_val:,.0f}"],
            textposition='outside',
            textfont={'size': 13, 'color': '#333'},
            hovertemplate='<b>X2: 超過利潤価値</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False
        ))
        cumulative += x2_val
        
        # X3-X12: Individual year growth values (each stacked)
        # X2 is fiscal_year + 1, so X3 starts at fiscal_year + 2
        for i in range(10):
            year_num = fiscal_year + i + 2
            growth_val = summary['x3_x12'][i] / unit_divisor if i < len(summary['x3_x12']) else 0
            traces.append(go.Bar(
                x=[f"X{i+3}:{i+1}年<br>FY{year_num}.{fiscal_month}"],
                y=[growth_val],
                base=[cumulative],
                marker={'color': '#dc3545', 'line': {'width': 0}},
                text=[f"{growth_val:,.0f}"],
                textposition='outside',
                textfont={'size': 13, 'color': '#333'},
                hovertemplate=f'<b>X{i+3}: {i+1}年成長価値</b><br>¥%{{y:,.0f}}<extra></extra>',
                showlegend=False
            ))
            cumulative += growth_val
        
        # X12': Perpetual Growth Value (if > 0, stacked)
        if summary['x12_prime'] > 0:
            x12p_val = summary['x12_prime'] / unit_divisor
            traces.append(go.Bar(
                x=["X12':永久成長率価値"],
                y=[x12p_val],
                base=[cumulative],
                marker={'color': '#dc3545', 'line': {'width': 0}},
                text=[f"{x12p_val:,.0f}"],
                textposition='outside',
                textfont={'size': 13, 'color': '#333'},
                hovertemplate='<b>X12\': 永久成長率価値</b><br>¥%{y:,.0f}<extra></extra>',
                showlegend=False
            ))
            cumulative += x12p_val
        
        # X13: 3-Layer Composite (株主価値構造) - CRITICAL per UI_GUIDELINES.md lines 73-77
        # Layer 1 (Blue - X1): base=[0]
        x1_val_chart = summary['x1'] / unit_divisor
        traces.append(go.Bar(
            x=[f"X13:株主価値構造<br>FY{fiscal_year}.{fiscal_month}"],
            y=[x1_val_chart],
            base=[0],
            marker={'color': '#1f4788'},
            text=[f"{x1_val_chart:,.0f}"],
            textposition='inside',
            textfont={'color': 'white'},
            hovertemplate='<b>X13 Layer 1: 株主資本簿価</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False,
            name='X13-L1'
        ))
        
        # Layer 2 (Green - X2): base=[x1_val]
        x2_val_chart = summary['x2'] / unit_divisor
        traces.append(go.Bar(
            x=[f"X13:株主価値構造<br>FY{fiscal_year}.{fiscal_month}"],
            y=[x2_val_chart],
            base=[x1_val_chart],
            marker={'color': '#28a745'},
            text=[f"{x2_val_chart:,.0f}"],
            textposition='inside',
            textfont={'color': 'white'},
            hovertemplate='<b>X13 Layer 2: 超過利潤価値</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False,
            name='X13-L2'
        ))
        
        # Layer 3 (Red - Growth): base=[x1_val + x2_val]
        growth_total_chart = summary['growth_value_total'] / unit_divisor
        traces.append(go.Bar(
            x=[f"X13:株主価値構造<br>FY{fiscal_year}.{fiscal_month}"],
            y=[growth_total_chart],
            base=[x1_val_chart + x2_val_chart],
            marker={'color': '#dc3545'},
            text=[f"{growth_total_chart:,.0f}"],
            textposition='inside',
            textfont={'color': 'white'},
            hovertemplate='<b>X13 Layer 3: 成長価値</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False,
            name='X13-L3'
        ))
        
        # X14: Shareholder Value (same as X13, shown separately)
        x14_val = summary['x14'] / unit_divisor
        traces.append(go.Bar(
            x=["X14:株主価値"],
            y=[x14_val],
            base=[0],
            marker={'color': '#17a2b8', 'line': {'width': 0}},
            text=[f"{x14_val:,.0f}"],
            textposition='outside',
            textfont={'size': 10, 'color': '#333'},
            hovertemplate='<b>X14: 株主価値</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False
        ))
        
        # X15: Gap (stacked on X14)
        x15_val = summary['x15'] / unit_divisor
        traces.append(go.Bar(
            x=["X15:ギャップ"],
            y=[x15_val],
            base=[x14_val],
            marker={'color': '#ffc107', 'line': {'width': 0}},
            text=[f"{x15_val:,.0f}"],
            textposition='outside',
            textfont={'size': 10, 'color': '#333'},
            hovertemplate='<b>X15: ギャップ</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False
        ))
        
        # X16: Market Cap (total height)
            
        x16_val = summary['x16'] / unit_divisor
        traces.append(go.Bar(
            x=[f"X16:時価総額<br>{market_cap_date_str}<br>終値ベース"],
            y=[x16_val],
            base=[0],
            marker={'color': '#6f42c1', 'line': {'width': 0}},
            text=[f"{x16_val:,.0f}"],
            textposition='outside',
            textfont={'size': 10, 'color': '#333'},
            hovertemplate='<b>X16: 時価総額</b><br>¥%{y:,.0f}<extra></extra>',
            showlegend=False
        ))
        
        fig = go.Figure(data=traces)
        
        fig.update_layout(
            title=f"EVA企業価値分解分析<br>{title_year}",
            xaxis={
                'title': '構成要素',
                'tickangle': -45,
                'automargin': True,
                'tickfont': {'size': 10}
            },
            yaxis={
                'title': f'金額 ({unit_label})',
                'tickformat': ',.0f',
                'automargin': True
            },
            barmode='overlay',
            height=700,
            plot_bgcolor='#fafafa',
            paper_bgcolor='white',
            showlegend=False,
            margin={'t': 60, 'r': 20, 'b': 80, 'l': 60, 'pad': 0}
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
        # Projection Table
        st.markdown("### 📅 年度別予測 (Projection)")
        
        display_df = df.copy()
        display_df['year_label'] = display_df['year_label'].apply(lambda x: x)
        display_df = display_df.set_index('year_label')
        
        # Select and Rename
        # Select and Rename
        cols_map = {
            'revenue': '売上高',
            'op_margin': '営業利益率',
            'op_profit': '営業利益',
            'nopat': 'NOPAT',
            'ic': '投下資本',
            'ic_ratio': 'IC/S比率',
            'roic': 'ROIC',
            'wacc': 'WACC',
            'value_creation_rate': '企業価値創造率=NOPAT率-WACC*IC/S比率',
            'roic_wacc_spread': 'ROIC - WACC',
            'roic_wacc_ratio': 'ROIC / WACC',
            'eva': 'EVA',
            'eva_change': 'EVA変化',
            'pv_of_eva_change': 'EVA変化PV'
        }
        
        final_df = display_df[cols_map.keys()].rename(columns=cols_map)
        
        # Adjust units for display
        money_cols = ['売上高', '営業利益', 'NOPAT', '投下資本', 'EVA', 'EVA変化', 'EVA変化PV']
        for c in money_cols:
            final_df[c] = final_df[c] / unit_divisor
            
        pct_cols = ['営業利益率', 'IC/S比率', 'ROIC', 'WACC', '企業価値創造率=NOPAT率-WACC*IC/S比率', 'ROIC - WACC']
        
        # Style
        format_dict = {}
        for c in pct_cols:
            format_dict[c] = '{:,.1%}'
        for c in money_cols:
            format_dict[c] = '{:,.0f}'
        format_dict['ROIC / WACC'] = '{:,.2f}倍'
        
        st.dataframe(
            final_df.style.format(format_dict)
                          .background_gradient(subset=['EVA'], cmap='RdYlGn'),
            use_container_width=True
        )

with tab_comparison:
    st.header("⚖️ モデル比較 (Scenario Comparison)")
    
    # Initialize DB for this tab
    if 'db' not in locals():
        db = get_db()
        
    scenarios_df = db.list_scenarios()
    
    if scenarios_df.empty:
        st.info("保存されたモデルがありません。比較するには、まず「単独分析」タブでモデルを保存してください。")
    else:
        # Create a dictionary for lookup
        scenario_map = {f"{row['scenario_id']}: {row['scenario_name']} ({row['input_mode']})": row['scenario_id'] for _, row in scenarios_df.iterrows()}
        
        selected_names = st.multiselect("比較するモデルを選択 (複数可)", options=list(scenario_map.keys()))
        
        if selected_names:
            selected_ids = [scenario_map[name] for name in selected_names]
            
            comp_data = []
            
            for sid in selected_ids:
                data = db.load_scenario(sid)
                if data:
                    res = data['results']
                    inputs = data['inputs']
                    
                    # Extract base params (handle formula vs table structure)
                    if data['scenario']['input_mode'] == 'formula':
                        base = inputs
                        initial_year = base.get('initial_year', '-')
                    else:
                        base = inputs.get('base_params', {})
                        initial_year = base.get('initial_year', '-')
                        
                    comp_data.append({
                        'Scenario': data['scenario']['scenario_name'],
                        'Mode': data['scenario']['input_mode'],
                        'Initial Year': initial_year,
                        'Market Cap (X16)': res['x16'],
                        'Shareholder Value (X14)': res['x14'],
                        'Gap (X15)': res['x15'],
                        'Book Value (X1)': res['x1'],
                        'Excess Profit Val (X2)': res['x2'],
                        'Growth Value (X3-X12)': res['growth_value_total']
                    })
            
            if comp_data:
                comp_df = pd.DataFrame(comp_data)
                
                # Display Dataframe
                st.subheader(f"📊 比較データテーブル (単位: {unit_label})")
                
                # Format for display
                disp_df = comp_df.copy()
                money_cols = ['Market Cap (X16)', 'Shareholder Value (X14)', 'Gap (X15)', 'Book Value (X1)', 'Excess Profit Val (X2)', 'Growth Value (X3-X12)']
                for c in money_cols:
                    disp_df[c] = disp_df[c] / unit_divisor
                
                st.dataframe(
                    disp_df.style.format({c: '{:,.0f}' for c in money_cols}),
                    use_container_width=True
                )
                
                # Comparison Chart
                st.subheader(f"📊 時価総額 (X16) 比較")
                
                fig = px.bar(
                    disp_df, 
                    x='Scenario', 
                    y='Market Cap (X16)', 
                    color='Scenario',
                    text='Market Cap (X16)',
                    title=f"時価総額比較 ({unit_label})",
                    barmode='group'
                )
                fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
                fig.update_layout(yaxis_title=f"金額 ({unit_label})")
                st.plotly_chart(fig, use_container_width=True)
                
                # Detailed Breakdown Chart (Stacked)
                st.subheader(f"📊 価値構成要素比較")
                # Stack: X1, X2, Growth
                stack_df = disp_df[['Scenario', 'Book Value (X1)', 'Excess Profit Val (X2)', 'Growth Value (X3-X12)']].melt(id_vars='Scenario', var_name='Component', value_name='Value')
                
                fig2 = px.bar(
                    stack_df,
                    x='Scenario',
                    y='Value',
                    color='Component',
                    title=f"価値構成要素比較 ({unit_label})",
                    barmode='stack'
                )
                fig2.update_layout(yaxis_title=f"金額 ({unit_label})")
                st.plotly_chart(fig2, use_container_width=True)

with tab_ai:
    # Pass current inputs to AI analyzer
    if st.session_state.input_mode == 'formula':
        current_inputs = st.session_state.inputs
        current_table = None
    else:
        # Table mode
        current_inputs = {
            'base_revenue': st.session_state.base_revenue,
            'base_op_profit': st.session_state.base_op_profit,
            'base_op_margin': st.session_state.base_op_margin,
            'base_invested_capital': st.session_state.base_invested_capital,
            'base_ic_s_ratio': st.session_state.base_ic_s_ratio,
            'base_wacc': st.session_state.base_wacc
        }
        current_table = st.session_state.table_data if 'table_data' in st.session_state else None
        
    ai_scenario_analyzer(
        inputs=current_inputs, 
        input_mode=st.session_state.input_mode,
        table_data=current_table
    )
