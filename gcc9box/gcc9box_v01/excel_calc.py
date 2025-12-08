#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Excel-like Calculation Module
Provides inline formula evaluation for input fields
"""

import streamlit as st
import re
import math

def safe_eval(expression, max_value=1000000000000000):  # 1000兆 max
    """
    Safely evaluate mathematical expressions
    Args:
        expression: String containing mathematical expression
        max_value: Maximum allowed value (1000兆)
    Returns:
        Evaluated result or None if error
    """
    try:
        # Remove spaces for processing
        expr = expression.strip()

        # Replace common symbols
        expr = expr.replace('×', '*').replace('÷', '/').replace('x', '*').replace('X', '*')
        expr = expr.replace('、', '').replace(',', '')  # Remove commas for calculation

        # Replace ^ with ** for exponentiation (Excel style)
        expr = expr.replace('^', '**')

        # Security: Only allow safe characters (now including **)
        allowed_chars = '0123456789+-*/().eE^ '
        if not all(c in allowed_chars + '*' for c in expr.replace('**', '^')):
            return None

        # Add math functions for better calculation support
        import math
        safe_dict = {
            'sqrt': math.sqrt,
            'pow': pow,
            'abs': abs,
            'round': round,
            'floor': math.floor,
            'ceil': math.ceil,
            'pi': math.pi,
            'e': math.e
        }

        # Evaluate the expression with math functions available
        result = eval(expr, {"__builtins__": {}}, safe_dict)

        # Check max limit (1000兆)
        if abs(result) > max_value:
            return f"Error: 最大値超過 (>{max_value:,})"

        return result
    except Exception as e:
        # Return None for any evaluation errors
        return None

def format_result(value, decimal_places=2):
    """
    Format number with commas and specified decimal places
    Args:
        value: Numeric value to format
        decimal_places: Number of decimal places
    Returns:
        Formatted string with commas
    """
    if value is None:
        return ""

    if isinstance(value, str):
        return value  # Return error messages as-is

    try:
        # Format with specified decimal places
        if decimal_places == 0:
            formatted = f"{value:,.0f}"
        else:
            formatted = f"{value:,.{decimal_places}f}"
        return formatted
    except:
        return str(value)

def render_calc_input(label, key, initial_value=0, decimal_places=2, step=None, help_text=None):
    """
    Render an input field with Excel-like calculation capability

    Args:
        label: Label for the input field
        key: Unique key for the input
        initial_value: Initial value
        decimal_places: Number of decimal places for display
        step: Step value for number input
        help_text: Help text for the field

    Returns:
        The calculated value (numeric) or initial value
    """

    # Create columns for input and result
    col1, col2 = st.columns([3, 1])

    with col1:
        # Text input for formulas
        input_key = f"{key}_input"
        calc_mode_key = f"{key}_calc_mode"

        # Check if we're in calculation mode
        if st.session_state.get(calc_mode_key, False):
            # Show text input for formula
            formula = st.text_input(
                label,
                value=st.session_state.get(input_key, str(initial_value)),
                key=input_key,
                help=help_text or "数式を入力 (例: (1000/200)*15) してEnterキー"
            )

            # Try to evaluate the formula
            result = safe_eval(formula)

            if result is not None and not isinstance(result, str):
                # Valid calculation
                value = result
                st.session_state[key] = value
            else:
                # Keep previous value if calculation fails
                value = st.session_state.get(key, initial_value)
        else:
            # Show number input
            value = st.number_input(
                label,
                value=st.session_state.get(key, initial_value),
                step=step,
                key=key,
                help=help_text
            )

    with col2:
        # Show result with copy button
        if st.session_state.get(calc_mode_key, False):
            formatted_result = format_result(value, decimal_places)
            st.markdown(f"<div style='padding: 8px; background: #f0f2f6; border-radius: 4px; margin-top: 25px;'><b>= {formatted_result}</b></div>", unsafe_allow_html=True)

            if st.button("📋", key=f"{key}_copy", help="結果をコピー"):
                st.write(f"<script>navigator.clipboard.writeText('{value}')</script>", unsafe_allow_html=True)
                st.success("コピーしました!")
        else:
            # Toggle to calculation mode button
            if st.button("🔢", key=f"{key}_toggle", help="計算モードに切替"):
                st.session_state[calc_mode_key] = True
                st.session_state[input_key] = str(value)
                st.rerun()

    # Add a row for calculation history if needed
    history_key = f"{key}_history"
    if history_key not in st.session_state:
        st.session_state[history_key] = []

    # If a calculation was performed, add to history
    if st.session_state.get(calc_mode_key, False) and value != initial_value:
        formula = st.session_state.get(input_key, "")
        if formula and formula not in [h[0] for h in st.session_state[history_key]]:
            st.session_state[history_key].append((formula, value))
            if len(st.session_state[history_key]) > 5:  # Keep last 5 calculations
                st.session_state[history_key].pop(0)

    return value

def render_calculation_row(row_key, decimal_places=2):
    """
    Render a standalone calculation row
    """
    col1, col2, col3 = st.columns([3, 2, 1])

    with col1:
        formula = st.text_input(
            "計算式",
            key=f"{row_key}_formula",
            placeholder="例: (1000/200)*15",
            label_visibility="collapsed"
        )

    result = None
    if formula:
        result = safe_eval(formula)

    with col2:
        if result is not None and not isinstance(result, str):
            formatted = format_result(result, decimal_places)
            st.markdown(f"<div style='padding: 8px; background: #e8f4f8; border: 1px solid #bee5eb; border-radius: 4px;'><b>= {formatted}</b></div>", unsafe_allow_html=True)
        elif isinstance(result, str):
            st.error(result)
        else:
            st.markdown("<div style='padding: 8px; color: #999;'>= 計算待ち</div>", unsafe_allow_html=True)

    with col3:
        if result is not None and not isinstance(result, str):
            if st.button("📋 コピー", key=f"{row_key}_copy"):
                # JavaScript to copy
                copy_script = f"""
                <script>
                navigator.clipboard.writeText('{result}').then(function() {{
                    console.log('Copied: {result}');
                }});
                </script>
                """
                st.markdown(copy_script, unsafe_allow_html=True)
                st.success("✓")

    return result

def render_multi_calc_section(section_key="calc_section", max_rows=10, decimal_places=2):
    """
    Render multiple calculation rows like Excel
    """
    if f"{section_key}_rows" not in st.session_state:
        st.session_state[f"{section_key}_rows"] = 1

    st.markdown("### 📊 計算セクション (Excel-like Calculations)")
    st.markdown(f"<div style='color: #666; font-size: 12px;'>最大値: 1,000兆 | 小数点: {decimal_places}桁</div>", unsafe_allow_html=True)

    # Render existing rows
    results = []
    for i in range(st.session_state[f"{section_key}_rows"]):
        st.markdown(f"**計算 {i+1}:**")
        result = render_calculation_row(f"{section_key}_row_{i}", decimal_places)
        results.append(result)

    # Add new row button
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("➕ 行を追加", key=f"{section_key}_add"):
            if st.session_state[f"{section_key}_rows"] < max_rows:
                st.session_state[f"{section_key}_rows"] += 1
                st.rerun()

    # Sum of all results
    valid_results = [r for r in results if r is not None and not isinstance(r, str)]
    if valid_results:
        total = sum(valid_results)
        st.markdown("---")
        st.markdown(f"**合計: {format_result(total, decimal_places)}**")

    return results