# UI Design Guidelines for GCC9BOX Project

## Critical UI Rules - NEVER FORGET!

### 📊 Enterprise Value Analysis Display (企業価値分析結果)

#### Layout Structure:
```
[X1 Card] + [X2 Card] + [X3-X12 Card] = [X14 Card] + [X15 Card] = [X16 Card]
```

#### **CRITICAL: Math Symbol Centering**
The `+` and `=` symbols **MUST** be perfectly vertically centered with the metric cards.

**CSS Requirements:**
```css
.math-symbol {
    font-size: 2.5rem;
    font-weight: 700;
    color: #1e3c72;
    text-align: center;
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
    min-height: 150px;  /* Match card height */
    margin: auto 0;     /* Perfect vertical centering */
}
```

**DO NOT:**
- ❌ Use `padding-top` or `padding-bottom` - this breaks centering
- ❌ Use fixed positioning
- ❌ Forget `min-height: 150px` to match card height

**DO:**
- ✅ Use `display: flex` with `align-items: center`
- ✅ Use `margin: auto 0` for perfect vertical centering
- ✅ Set `min-height: 150px` to match card minimum height

#### Card Display Order (MUST include all 6 cards):
1. **X1**: 株主資本簿価 (Book Value) - Blue gradient
2. **X2**: 超過利潤価値 (Excess Profit) - Green gradient
3. **X3-X12**: 成長価値 (Growth Value) - Red gradient
4. **X14**: 株主価値 (Shareholder Value) - Teal gradient
5. **X15**: ギャップ (Gap) - Yellow gradient
6. **X16**: 時価総額 (Market Cap) - Purple gradient

#### Column Layout:
```python
cols = st.columns([3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3])
# [Card, +, Card, +, Card, =, Card, +, Card, =, Card]
```

**NEVER skip cols[0]!** Always start with X1 card at `cols[0]`.

---

### 📈 Hybrid Waterfall Chart (EVA企業価値分析結果)

#### **CRITICAL: Chart Structure**
The chart is a **Hybrid Waterfall + Stacked Bar** chart. It is **NOT** a standard waterfall or standard stacked chart.

**Implementation Rules:**
1.  **Barmode**: MUST use `barmode='overlay'`
2.  **Manual Stacking**: MUST use `base=[...]` parameter for every bar to control its vertical start position.
3.  **No Red Line**: Do NOT include a cumulative EVA line.

#### **Bar Logic (Left to Right):**
1.  **X1 (Book Value)**: `base=[0]`
2.  **X2 (Excess Profit)**: `base=[cumulative]` (Floats on top of X1)
3.  **X3-X12 (Growth)**: `base=[cumulative]` (Floats on top of previous)
4.  **X13 (Stacked Composition)**:
    - **Layer 1 (Blue)**: `base=[0]`
    - **Layer 2 (Green)**: `base=[x1_val]`
    - **Layer 3 (Red)**: `base=[x1_val + x2_val]`
    - *Note: X13 visually equals X14 height*
5.  **X14 (Shareholder Value)**: `base=[0]`
6.  **X15 (Gap)**: `base=[x14_val]` (Floats on top of X14)
7.  **X16 (Market Cap)**: `base=[0]`

#### **Legend Order (Strict):**
1.  X1: 株主資本簿価
2.  X2: 超過利潤価値
3.  X3-X12: 成長価値
4.  X12': 永久成長価値
5.  X13: 株主価値構造 (3層)
6.  X14: 株主価値
7.  X15: ギャップ
8.  X16: 時価総額

**NEVER change this structure!** It is critical for the financial visualization logic.

---

## Color Palette

### Metric Cards & Chart Bars:
- **X1 (Book Value)**: `#1f4788` → `#152f5f` (Dark Blue)
- **X2 (Excess Profit)**: `#28a745` → `#1e7e34` (Green)
- **X3-X12 (Growth)**: `#dc3545` → `#b02a37` (Red)
- **X14 (Shareholder Value)**: `#17a2b8` → `#138496` (Teal)
- **X15 (Gap)**: `#ffc107` → `#e0a800` (Yellow, text: `#333`)
- **X16 (Market Cap)**: `#6f42c1` → `#5a32a3` (Purple)

### Math Symbols:
- Color: `#1e3c72` (Dark Blue)
- Size: `2.5rem`
- Weight: `700` (Bold)

---

## Testing Checklist

Before committing any UI changes, verify:
- [ ] All 6 cards are displayed (X1, X2, X3-X12, X14, X15, X16)
- [ ] Math symbols (`+`, `=`) are perfectly vertically centered
- [ ] Chart shows **floating bars** for X2, Growth, and X15 (Waterfall effect)
- [ ] Chart shows **stacked bar** for X13 (3 layers)
- [ ] Legend is in correct order
- [ ] Layout is responsive and doesn't break on different screen sizes

---

## Common Mistakes to Avoid

1.  **Forgetting X1 Card**: Always include the Book Value card at `cols[0]`
2.  **Symbol Alignment**: Don't use padding for centering - use flexbox + margin
3.  **Chart Mode**: Do NOT use `barmode='stack'` or `barmode='group'`. Use `overlay` + manual `base`.
4.  **Red Line**: Do NOT add a cumulative line to the chart.

---

**REMEMBER: This UI is critical for the enterprise value analysis. Any changes must maintain perfect visual alignment!**
