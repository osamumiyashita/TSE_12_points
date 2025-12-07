# Step-by-Step Integration Instructions
# =====================================

## ✅ STEP 1: Test Database Module

**File**: `step1_test_database.py`

**Run**:
```bash
python step1_test_database.py
```

**Expected Output**:
- ✅ Database initialized successfully
- ✅ Saved scenario with ID: 1
- ✅ Found 1 scenario(s)
- ✅ Loaded scenario: Test Scenario 1
- ✅ Deleted test scenario
- ✅ STEP 1 COMPLETE

**If this works**, the database module is ready!

---

## ✅ STEP 2: Test Table Input POC

**File**: `step2_table_poc.py`

**Run**:
```bash
streamlit run step2_table_poc.py
```

**What to test**:
1. Select "テーブル (Table)" mode
2. Edit values in the table
3. Change additional parameters
4. Click "計算実行" button
5. Verify table data displays correctly

**Expected Result**:
- Editable table appears
- Can modify all numeric values
- Button click shows success message
- Table data is preserved

**If this works**, the table UI is ready!

---

## 🔧 STEP 3: Integrate into Main App

### Part A: Add Table Mode Handler to calculations.py

**Location**: `calculations.py`, after line 6 (after `__init__` method)

**Add this method**:

```python
def _calculate_from_table(self, inputs):
    """
    Calculate financial projections from table data (year-by-year inputs)
    """
    table_data = inputs['table_data']
    years = []
    prev_eva = 0
    
    # Parse start year
    try:
        start_year_str, start_month_str = inputs['year'].split('-')
        start_year = int(start_year_str)
        start_month = int(start_month_str)
    except:
        start_year = 2025
        start_month = 3
    
    for year in range(11):  # 0 to 10
        y_data = {}
        y_data['year_index'] = year
        
        # Label
        current_proj_year = start_year + year
        y_data['year_label'] = f"FY{current_proj_year}.{str(start_month).zfill(2)}"
        
        # Get data from table (convert millions to yen)
        y_data['revenue'] = table_data.iloc[year]['売上高 (百万円)'] * 1000000
        nopat_margin = table_data.iloc[year]['NOPAT率 (%)'] / 100.0
        y_data['ic_ratio'] = table_data.iloc[year]['IC/S比率 (%)'] / 100.0
        wacc = table_data.iloc[year]['WACC (%)'] / 100.0
        
        # Calculations
        y_data['ic'] = y_data['revenue'] * y_data['ic_ratio']
        y_data['nopat'] = y_data['revenue'] * nopat_margin
        y_data['nopat_margin'] = nopat_margin
        y_data['op_profit'] = y_data['nopat'] / (1 - inputs['taxRate']) if inputs['taxRate'] < 1 else y_data['nopat']
        y_data['op_margin'] = y_data['op_profit'] / y_data['revenue'] if y_data['revenue'] != 0 else 0
        y_data['roic'] = y_data['nopat'] / y_data['ic'] if y_data['ic'] != 0 else 0
        
        # Value Creation Rate
        y_data['value_creation_rate'] = nopat_margin - (y_data['ic_ratio'] * wacc)
        y_data['eva'] = y_data['revenue'] * y_data['value_creation_rate']
        
        if year > 0:
            y_data['eva_change'] = y_data['eva'] - prev_eva
        else:
            y_data['eva_change'] = 0
        
        y_data['pv_factor'] = (1 + wacc) ** (-year)
        y_data['roic_wacc_spread'] = y_data['roic'] - wacc
        y_data['roic_wacc_ratio'] = y_data['roic'] / wacc if wacc != 0 else 0
        
        if year == 0:
            y_data['pv_of_eva'] = y_data['eva'] / wacc if wacc != 0 else 0
            y_data['pv_of_eva_change'] = y_data['pv_of_eva']
        else:
            y_data['pv_of_eva_change'] = (y_data['eva_change'] / wacc) * y_data['pv_factor'] if wacc != 0 else 0
        
        years.append(y_data)
        prev_eva = y_data['eva']
    
    # Create DataFrame
    df = pd.DataFrame(years)
    
    # Valuation Summary
    x1 = inputs['bookValueEquity']
    x2 = years[0]['pv_of_eva']
    x3_x12_list = [y['pv_of_eva_change'] for y in years[1:]]
    x3_x12_sum = sum(x3_x12_list)
    
    # X12': Perpetual Growth Value
    x12_prime = 0
    if inputs['perpetualGrowth'] > 0:
        year10 = years[10]
        wacc_year10 = table_data.iloc[10]['WACC (%)'] / 100.0
        denominator = wacc_year10 - inputs['perpetualGrowth']
        if denominator != 0:
            x12_prime = (year10['eva'] * inputs['perpetualGrowth']) / denominator * year10['pv_factor']
    
    x14 = x1 + x2 + x3_x12_sum + x12_prime
    x16 = inputs['marketCap']
    x15 = x16 - x14
    
    summary = {
        'x1': x1,
        'x2': x2,
        'x3_x12': x3_x12_list,
        'x12_prime': x12_prime,
        'growth_value_total': x3_x12_sum + x12_prime,
        'x14': x14,
        'x15': x15,
        'x16': x16,
        'gap_percent': (x15 / x14 * 100) if x14 != 0 else 0
    }
    
    return df, summary
```

**Then update the `calculate` method** (line 8-28):

Find the line that says:
```python
def calculate(self, inputs):
    """
    Calculates the financial projection based on inputs.
```

Add this RIGHT AFTER the docstring (before the `# Initialize variables` line):

```python
    # Check if table mode
    if inputs.get('table_mode', False):
        return self._calculate_from_table(inputs)
```

---

### Part B: Add Table Mode to app.py

**Location**: `app.py`, line 183 (after the input section header)

**Find this line**:
```python
st.markdown('<div class="section-title">📝 分析パラメーター入力 (15項目)</div>', unsafe_allow_html=True)
```

**Add RIGHT AFTER it** (use the code from `step2_table_poc.py` but with full features):

See `IMPLEMENTATION_GUIDE.md` for the complete code to add.

---

### Part C: Update Calculation Logic in app.py

**Location**: `app.py`, around line 358-382

**Find**:
```python
# --- Calculation & Results ---
if submitted:
```

**Replace with** the dual-mode logic from `IMPLEMENTATION_GUIDE.md`

---

## 📋 Testing Checklist

After Step 3:

- [ ] Formula mode still works (existing functionality)
- [ ] Table mode appears when selected
- [ ] Can edit table values
- [ ] Calculation runs in table mode
- [ ] Waterfall chart displays correctly
- [ ] Projection table shows correct data
- [ ] Can switch between modes

---

## 🆘 If Something Goes Wrong

1. **Backup first**: Files are already backed up in `old/` directory
2. **Restore if needed**: `copy old\03_HighFidelity_UI_20251129\app.py app.py`
3. **Check syntax**: Look for missing colons, brackets, indentation
4. **Test incrementally**: Add one piece at a time

---

## 📞 Need Help?

- Check `IMPLEMENTATION_GUIDE.md` for detailed code
- Review `draw.io/` diagrams for architecture
- Test with `step2_table_poc.py` first
- Ask me for clarification on any step!
