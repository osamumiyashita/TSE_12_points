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
    Render multiple calculation rows like Excel with persistent storage
    """
    # Initialize rows if not present
    if f"{section_key}_rows" not in st.session_state:
        st.session_state[f"{section_key}_rows"] = 1

    # Initialize stored calculations if not present
    if f"{section_key}_stored_calcs" not in st.session_state:
        st.session_state[f"{section_key}_stored_calcs"] = {}

    st.markdown("### 📊 計算セクション (Excel-like Calculations)")
    st.markdown(f"<div style='color: #666; font-size: 12px;'>最大値: 1,000兆 | 小数点: {decimal_places}桁</div>", unsafe_allow_html=True)

    # Render existing rows
    results = []
    for i in range(st.session_state[f"{section_key}_rows"]):
        st.markdown(f"**計算 {i+1}:**")
        result = render_calculation_row(f"{section_key}_row_{i}", decimal_places)

        # Store the result in session state for persistence
        if result is not None and not isinstance(result, str):
            st.session_state[f"{section_key}_stored_calcs"][f"row_{i}"] = {
                'formula': st.session_state.get(f"{section_key}_row_{i}_formula", ""),
                'result': result
            }
        results.append(result)

    # Control buttons
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("➕ 行を追加", key=f"{section_key}_add"):
            if st.session_state[f"{section_key}_rows"] < max_rows:
                st.session_state[f"{section_key}_rows"] += 1
                st.rerun()

    with col2:
        if st.button("🗑️ データ削除", key=f"{section_key}_delete", help="全ての計算データを削除"):
            # Clear all calculation data
            st.session_state[f"{section_key}_rows"] = 1
            st.session_state[f"{section_key}_stored_calcs"] = {}
            # Clear all formula inputs
            for i in range(max_rows):
                formula_key = f"{section_key}_row_{i}_formula"
                if formula_key in st.session_state:
                    del st.session_state[formula_key]
            st.rerun()

    # Display stored calculations summary
    if st.session_state[f"{section_key}_stored_calcs"]:
        st.markdown("---")
        st.markdown("**💾 保存された計算:**")
        for row_key, data in st.session_state[f"{section_key}_stored_calcs"].items():
            if data['formula']:
                st.markdown(f"• {data['formula']} = {format_result(data['result'], decimal_places)}")

    # Sum of all results (including stored)
    valid_results = [r for r in results if r is not None and not isinstance(r, str)]
    if valid_results:
        total = sum(valid_results)
        st.markdown("---")
        st.markdown(f"**合計: {format_result(total, decimal_places)}**")

    return results

def render_excel_calc_widget(widget_key="excel_widget", show_in_sidebar=False, decimal_places=2):
    """
    Render a compact Excel-like calculation widget with persistent storage

    Args:
        widget_key: Unique key for this widget instance
        show_in_sidebar: If True, render in sidebar
        decimal_places: Number of decimal places for display

    Returns:
        The last calculated result or None
    """
    # Initialize widget state if not present
    if f"{widget_key}_history" not in st.session_state:
        st.session_state[f"{widget_key}_history"] = []

    if f"{widget_key}_show" not in st.session_state:
        st.session_state[f"{widget_key}_show"] = False

    container = st.sidebar if show_in_sidebar else st.container()

    with container:
        # Toggle button for showing/hiding the calculator
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button("🧮 Excel計算", key=f"{widget_key}_toggle",
                        help="Excel形式の計算機を開く"):
                st.session_state[f"{widget_key}_show"] = not st.session_state[f"{widget_key}_show"]
                st.rerun()

        with col2:
            if st.session_state[f"{widget_key}_history"]:
                if st.button("🗑️", key=f"{widget_key}_clear",
                           help="計算履歴をクリア"):
                    st.session_state[f"{widget_key}_history"] = []
                    if f"{widget_key}_formula" in st.session_state:
                        del st.session_state[f"{widget_key}_formula"]
                    st.rerun()

        # Show calculator if toggled
        if st.session_state[f"{widget_key}_show"]:
            st.markdown("---")
            st.markdown("**📊 Excel形式計算**")
            st.markdown("<div style='font-size: 11px; color: #666;'>例: (1000/200)*15 または 20000/12^(1/2)</div>",
                       unsafe_allow_html=True)

            # Input field
            formula = st.text_input(
                "計算式",
                key=f"{widget_key}_formula",
                placeholder="数式を入力してEnter",
                label_visibility="collapsed"
            )

            # Calculate result
            result = None
            if formula:
                result = safe_eval(formula)

                if result is not None and not isinstance(result, str):
                    # Display result
                    formatted = format_result(result, decimal_places)
                    st.markdown(
                        f"<div style='padding: 10px; background: #e8f4f8; "
                        f"border: 2px solid #5cb3cc; border-radius: 5px; "
                        f"text-align: center; font-size: 18px; font-weight: bold;'>"
                        f"= {formatted}</div>",
                        unsafe_allow_html=True
                    )

                    # Add to history
                    history_entry = (formula, result)
                    if history_entry not in st.session_state[f"{widget_key}_history"]:
                        st.session_state[f"{widget_key}_history"].append(history_entry)
                        # Keep only last 10 calculations
                        if len(st.session_state[f"{widget_key}_history"]) > 10:
                            st.session_state[f"{widget_key}_history"].pop(0)

                    # Copy button
                    if st.button(f"📋 結果をコピー ({formatted})", key=f"{widget_key}_copy"):
                        # Note: Clipboard functionality requires JavaScript
                        st.success(f"コピー用: {result}")

                elif isinstance(result, str):
                    st.error(result)

            # Show history
            if st.session_state[f"{widget_key}_history"]:
                st.markdown("**📜 計算履歴:**")
                for i, (hist_formula, hist_result) in enumerate(reversed(st.session_state[f"{widget_key}_history"][-5:])):
                    st.markdown(
                        f"<div style='font-size: 12px; padding: 2px; color: #555;'>"
                        f"{hist_formula} = {format_result(hist_result, decimal_places)}</div>",
                        unsafe_allow_html=True
                    )

            st.markdown("---")

            return result

    return None