import os

file_path = 'app.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the line index for "Input Mode Selector"
start_index = -1
for i, line in enumerate(lines):
    if "Input Mode Selector" in line and "st.markdown" not in line:
        start_index = i
        break

if start_index == -1:
    print("Could not find insertion point")
    exit(1)

# Split content
header_part = lines[:start_index]
content_to_indent = lines[start_index:]

# Prepare new lines
new_lines = header_part[:]
new_lines.append('\n# Create Tabs\n')
new_lines.append('tab_analysis, tab_comparison = st.tabs(["📊 単独分析 (Analysis)", "⚖️ シナリオ比較 (Comparison)"])\n\n')
new_lines.append('with tab_analysis:\n')

# Indent content
for line in content_to_indent:
    new_lines.append('    ' + line)

# Append comparison logic
comparison_logic = """
# --- Scenario Comparison Tab ---
with tab_comparison:
    st.header("⚖️ シナリオ比較")
    
    scenarios_df = db.list_scenarios()
    if scenarios_df.empty:
        st.info("保存されたシナリオがありません。")
    else:
        # Create a dictionary for lookup
        scenario_map = {f"{row['scenario_id']}: {row['scenario_name']} ({row['input_mode']})": row['scenario_id'] for _, row in scenarios_df.iterrows()}
        
        selected_names = st.multiselect("比較するシナリオを選択 (複数可)", options=list(scenario_map.keys()))
        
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
                    else:
                        base = inputs['base_params']
                        
                    comp_data.append({
                        'Scenario': data['scenario']['scenario_name'],
                        'Mode': data['scenario']['input_mode'],
                        'Initial Year': base.get('initial_year', '-'),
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
                st.subheader("📊 比較データテーブル")
                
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
                st.subheader("📊 時価総額 (X16) 比較")
                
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
                st.subheader("📊 価値構成要素比較")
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
"""

new_lines.append(comparison_logic)

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Successfully refactored app.py")
