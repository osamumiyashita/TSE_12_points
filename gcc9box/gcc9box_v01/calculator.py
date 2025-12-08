#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Commercial-Free Calculator Module
License: MIT License (Free for commercial use)
Author: J-Phoenix Research Inc.
Version: 1.0.0
Description: A professional calculator component for Streamlit applications
"""

import streamlit as st
import math

class Calculator:
    """
    MIT Licensed Calculator - Free for commercial use
    """

    def __init__(self):
        if 'calc_display' not in st.session_state:
            st.session_state.calc_display = "0"
        if 'calc_memory' not in st.session_state:
            st.session_state.calc_memory = 0
        if 'calc_operation' not in st.session_state:
            st.session_state.calc_operation = None
        if 'calc_previous' not in st.session_state:
            st.session_state.calc_previous = 0
        if 'calc_new_number' not in st.session_state:
            st.session_state.calc_new_number = True
        if 'calc_history' not in st.session_state:
            st.session_state.calc_history = []

    def add_to_display(self, value):
        """Add digit or decimal to display"""
        if st.session_state.calc_new_number:
            st.session_state.calc_display = str(value)
            st.session_state.calc_new_number = False
        else:
            if value == '.' and '.' in st.session_state.calc_display:
                return
            if st.session_state.calc_display == "0" and value != '.':
                st.session_state.calc_display = str(value)
            else:
                st.session_state.calc_display += str(value)

    def set_operation(self, op):
        """Set mathematical operation"""
        if not st.session_state.calc_new_number:
            self.calculate()
        st.session_state.calc_operation = op
        st.session_state.calc_previous = float(st.session_state.calc_display)
        st.session_state.calc_new_number = True

    def calculate(self):
        """Perform calculation"""
        try:
            current = float(st.session_state.calc_display)
            if st.session_state.calc_operation == '+':
                result = st.session_state.calc_previous + current
            elif st.session_state.calc_operation == '-':
                result = st.session_state.calc_previous - current
            elif st.session_state.calc_operation == '*':
                result = st.session_state.calc_previous * current
            elif st.session_state.calc_operation == '/':
                if current != 0:
                    result = st.session_state.calc_previous / current
                else:
                    st.session_state.calc_display = "Error"
                    return
            elif st.session_state.calc_operation == '%':
                result = st.session_state.calc_previous * (current / 100)
            else:
                result = current

            # Format result
            if result == int(result):
                st.session_state.calc_display = str(int(result))
            else:
                st.session_state.calc_display = f"{result:.10f}".rstrip('0').rstrip('.')

            # Add to history
            if st.session_state.calc_operation:
                history_entry = f"{st.session_state.calc_previous} {st.session_state.calc_operation} {current} = {st.session_state.calc_display}"
                st.session_state.calc_history.append(history_entry)
                if len(st.session_state.calc_history) > 10:
                    st.session_state.calc_history.pop(0)

            st.session_state.calc_operation = None
            st.session_state.calc_new_number = True
        except:
            st.session_state.calc_display = "Error"

    def clear(self):
        """Clear display"""
        st.session_state.calc_display = "0"
        st.session_state.calc_operation = None
        st.session_state.calc_previous = 0
        st.session_state.calc_new_number = True

    def clear_all(self):
        """Clear all including memory"""
        self.clear()
        st.session_state.calc_memory = 0
        st.session_state.calc_history = []

    def backspace(self):
        """Remove last digit"""
        if not st.session_state.calc_new_number:
            if len(st.session_state.calc_display) > 1:
                st.session_state.calc_display = st.session_state.calc_display[:-1]
            else:
                st.session_state.calc_display = "0"
                st.session_state.calc_new_number = True

    def memory_add(self):
        """Add to memory"""
        st.session_state.calc_memory += float(st.session_state.calc_display)

    def memory_subtract(self):
        """Subtract from memory"""
        st.session_state.calc_memory -= float(st.session_state.calc_display)

    def memory_recall(self):
        """Recall from memory"""
        st.session_state.calc_display = str(st.session_state.calc_memory)
        st.session_state.calc_new_number = True

    def memory_clear(self):
        """Clear memory"""
        st.session_state.calc_memory = 0

    def sqrt(self):
        """Square root"""
        try:
            value = float(st.session_state.calc_display)
            if value >= 0:
                result = math.sqrt(value)
                if result == int(result):
                    st.session_state.calc_display = str(int(result))
                else:
                    st.session_state.calc_display = f"{result:.10f}".rstrip('0').rstrip('.')
            else:
                st.session_state.calc_display = "Error"
            st.session_state.calc_new_number = True
        except:
            st.session_state.calc_display = "Error"

    def percentage(self):
        """Convert to percentage"""
        try:
            value = float(st.session_state.calc_display)
            result = value / 100
            st.session_state.calc_display = f"{result:.10f}".rstrip('0').rstrip('.')
            st.session_state.calc_new_number = True
        except:
            st.session_state.calc_display = "Error"

    def negate(self):
        """Change sign"""
        try:
            value = float(st.session_state.calc_display)
            result = -value
            if result == int(result):
                st.session_state.calc_display = str(int(result))
            else:
                st.session_state.calc_display = f"{result:.10f}".rstrip('0').rstrip('.')
            st.session_state.calc_new_number = True
        except:
            st.session_state.calc_display = "Error"

def render_calculator():
    """
    Render calculator UI
    Returns the current display value for copying
    """
    calc = Calculator()

    # Custom CSS for calculator
    st.markdown("""
    <style>
    .calc-display {
        background: #2c3e50;
        color: #fff;
        font-size: 24px;
        padding: 15px;
        border-radius: 5px;
        text-align: right;
        margin-bottom: 10px;
        font-family: 'Courier New', monospace;
        min-height: 50px;
        word-break: break-all;
    }
    .calc-memory {
        background: #34495e;
        color: #ecf0f1;
        padding: 5px 10px;
        border-radius: 3px;
        font-size: 12px;
        margin-bottom: 5px;
    }
    .calc-button {
        width: 100%;
        height: 50px;
        font-size: 18px;
        margin: 2px;
    }
    .calc-history {
        background: #ecf0f1;
        padding: 10px;
        border-radius: 5px;
        max-height: 150px;
        overflow-y: auto;
        font-size: 12px;
        margin-top: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Display
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f'<div class="calc-display" id="calc-display-value">{st.session_state.calc_display}</div>', unsafe_allow_html=True)
    with col2:
        if st.button("📋 コピー", key="calc_copy", help="結果をコピー"):
            # JavaScript to copy to clipboard
            copy_script = f"""
            <script>
            const text = '{st.session_state.calc_display}';
            if (navigator.clipboard) {{
                navigator.clipboard.writeText(text).then(function() {{
                    console.log('Copied to clipboard:', text);
                }});
            }} else {{
                // Fallback for older browsers
                const textArea = document.createElement("textarea");
                textArea.value = text;
                document.body.appendChild(textArea);
                textArea.select();
                document.execCommand('copy');
                document.body.removeChild(textArea);
            }}
            </script>
            """
            st.markdown(copy_script, unsafe_allow_html=True)
            st.success("📋 コピーしました！")

    # Memory indicator
    if st.session_state.calc_memory != 0:
        st.markdown(f'<div class="calc-memory">M: {st.session_state.calc_memory}</div>', unsafe_allow_html=True)

    # Calculator buttons
    # Row 1 - Memory operations
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        if st.button("MC", key="mc", use_container_width=True):
            calc.memory_clear()
    with col2:
        if st.button("MR", key="mr", use_container_width=True):
            calc.memory_recall()
    with col3:
        if st.button("M+", key="m_add", use_container_width=True):
            calc.memory_add()
    with col4:
        if st.button("M-", key="m_sub", use_container_width=True):
            calc.memory_subtract()
    with col5:
        if st.button("⌫", key="backspace", use_container_width=True):
            calc.backspace()

    # Row 2 - Clear and operations
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        if st.button("C", key="clear", use_container_width=True):
            calc.clear()
    with col2:
        if st.button("AC", key="clear_all", use_container_width=True):
            calc.clear_all()
    with col3:
        if st.button("√", key="sqrt", use_container_width=True):
            calc.sqrt()
    with col4:
        if st.button("%", key="percent", use_container_width=True):
            calc.percentage()
    with col5:
        if st.button("÷", key="divide", use_container_width=True):
            calc.set_operation('/')

    # Row 3 - 7, 8, 9, ×
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        if st.button("7", key="7", use_container_width=True):
            calc.add_to_display(7)
    with col2:
        if st.button("8", key="8", use_container_width=True):
            calc.add_to_display(8)
    with col3:
        if st.button("9", key="9", use_container_width=True):
            calc.add_to_display(9)
    with col4:
        if st.button("×", key="multiply", use_container_width=True):
            calc.set_operation('*')
    with col5:
        if st.button("±", key="negate", use_container_width=True):
            calc.negate()

    # Row 4 - 4, 5, 6, -
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        if st.button("4", key="4", use_container_width=True):
            calc.add_to_display(4)
    with col2:
        if st.button("5", key="5", use_container_width=True):
            calc.add_to_display(5)
    with col3:
        if st.button("6", key="6", use_container_width=True):
            calc.add_to_display(6)
    with col4:
        if st.button("-", key="subtract", use_container_width=True):
            calc.set_operation('-')
    with col5:
        pass  # Empty column for alignment

    # Row 5 - 1, 2, 3, +
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        if st.button("1", key="1", use_container_width=True):
            calc.add_to_display(1)
    with col2:
        if st.button("2", key="2", use_container_width=True):
            calc.add_to_display(2)
    with col3:
        if st.button("3", key="3", use_container_width=True):
            calc.add_to_display(3)
    with col4:
        if st.button("+", key="add", use_container_width=True):
            calc.set_operation('+')
    with col5:
        pass  # Empty column for alignment

    # Row 6 - 0, ., =
    col1, col2, col3 = st.columns([2, 1, 2])
    with col1:
        if st.button("0", key="0", use_container_width=True):
            calc.add_to_display(0)
    with col2:
        if st.button(".", key="decimal", use_container_width=True):
            calc.add_to_display('.')
    with col3:
        if st.button("=", key="equals", use_container_width=True):
            calc.calculate()

    # History
    if st.session_state.calc_history:
        st.markdown("### 履歴 (History)")
        st.markdown('<div class="calc-history">', unsafe_allow_html=True)
        for entry in reversed(st.session_state.calc_history):
            st.text(entry)
        st.markdown('</div>', unsafe_allow_html=True)

    return st.session_state.calc_display

# MIT License
"""
MIT License

Copyright (c) 2024 J-Phoenix Research Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""