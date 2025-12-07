"""
AI Features Module for GCC9BOX v01
Handles AI-powered scenario analysis using Gemini and Claude APIs.
"""

import streamlit as st
import pandas as pd
from api_config import get_gemini_client, get_claude_client, api_config

def ai_scenario_analyzer(inputs, input_mode, table_data=None):
    """
    AI-powered scenario analysis feature
    
    Args:
        inputs (dict): Current scenario inputs (formula mode) or base params (table mode)
        input_mode (str): 'formula' or 'table'
        table_data (pd.DataFrame): Data for table mode
    """
    
    st.header("🤖 AI Scenario Analysis")
    
    # Check which APIs are configured
    configured_apis = api_config.get_configured_apis()
    
    if not configured_apis:
        st.warning("⚠️ No AI APIs configured. Please set up your API keys in the .env file.")
        st.info("See API_SETUP.md for configuration instructions.")
        return
    
    st.success(f"✓ Configured APIs: {', '.join(configured_apis)}")
    
    # Select AI provider
    ai_provider = st.selectbox(
        "Select AI Provider",
        options=configured_apis,
        help="Choose which AI service to use for analysis"
    )
    
    # Prepare data for analysis
    if input_mode == 'formula':
        revenue = inputs.get('revenue', 0) / 1000000  # Convert to millions for prompt if needed, or keep raw
        # Note: inputs are in raw units (yen). Let's convert to millions for readability in prompt
        revenue_m = inputs.get('revenue', 0) / 1000000
        op_profit_m = inputs.get('op_profit', 0) / 1000000
        op_margin = inputs.get('op_margin', 0)
        ic_m = inputs.get('ic', 0) / 1000000
        ic_ratio = inputs.get('ic_ratio', 0) / 100.0 # Ratio as decimal
        wacc = inputs.get('wacc', 0)
        growth_rate = inputs.get('growth_rate', 0)
        years = 10 # Default for formula mode
        
    else:
        # Table mode - use base params or first year data
        # Use base params for simplicity in this version, or aggregate table data
        revenue_m = inputs.get('base_revenue', 0) # Already in millions in table mode base params? 
        # Wait, base_revenue in app.py seems to be raw value, but displayed in millions.
        # Let's check app.py: st.session_state.base_revenue = displayed_revenue * input_multiplier
        # So it is raw value.
        revenue_m = inputs.get('base_revenue', 0) / 1000000
        op_profit_m = inputs.get('base_op_profit', 0) / 1000000
        op_margin = inputs.get('base_op_margin', 0)
        ic_m = inputs.get('base_invested_capital', 0) / 1000000
        ic_ratio = inputs.get('base_ic_s_ratio', 0) / 100.0
        wacc = inputs.get('base_wacc', 0)
        growth_rate = 0 # Variable in table mode
        years = 10

    # Analysis type
    analysis_type = st.selectbox(
        "Analysis Type",
        options=[
            "Scenario Evaluation",
            "Optimization Suggestions",
            "Risk Assessment",
            "Comparative Analysis",
            "Custom Query"
        ]
    )
    
    # Custom query for flexible analysis
    custom_query = None
    if analysis_type == "Custom Query":
        custom_query = st.text_area(
            "Enter your question",
            placeholder="e.g., What are the key drivers of value creation in this scenario?"
        )
    
    # Analyze button
    if st.button("🔍 Analyze with AI", type="primary"):
        # Prepare the prompt
        prompt = create_analysis_prompt(
            analysis_type=analysis_type,
            revenue_m=revenue_m,
            op_margin=op_margin,
            ic_ratio=ic_ratio,
            wacc=wacc,
            growth_rate=growth_rate,
            years=years,
            custom_query=custom_query,
            input_mode=input_mode
        )
        
        # Generate analysis
        with st.spinner(f"Analyzing with {ai_provider}..."):
            try:
                if ai_provider == "Gemini":
                    result = analyze_with_gemini(prompt)
                elif ai_provider == "Claude":
                    result = analyze_with_claude(prompt)
                else:
                    st.error(f"Provider {ai_provider} not implemented")
                    return
                
                # Display results
                st.subheader("📊 Analysis Results")
                st.markdown(result)
                
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
                st.info("Please check your API key configuration and internet connection.")


def create_analysis_prompt(analysis_type, revenue_m, op_margin, ic_ratio, 
                          wacc, growth_rate, years, custom_query=None, input_mode='formula'):
    """Create a detailed prompt for AI analysis"""
    
    base_context = f"""
You are a financial analyst expert. Analyze the following business scenario:

**Financial Parameters (Initial/Base Year):**
- Revenue: {revenue_m:,.0f} Million JPY
- Operating Profit Margin: {op_margin:.2f}%
- IC/S Ratio (Invested Capital to Sales): {ic_ratio:.2f} (Ratio)
- WACC (Weighted Average Cost of Capital): {wacc:.2f}%
- Projection Period: {years} years
"""

    if input_mode == 'formula':
        base_context += f"- Expected Growth Rate: {growth_rate:.2f}%\n"
    else:
        base_context += "- Growth Rate: Variable (Table Mode)\n"

    base_context += f"""
**Calculated Metrics (Initial):**
- Operating Profit: {revenue_m * op_margin / 100:,.0f} Million JPY
- Invested Capital: {revenue_m * ic_ratio:,.0f} Million JPY
- ROIC: {(op_margin / ic_ratio if ic_ratio > 0 else 0):.2f}%
- Economic Spread: {(op_margin / ic_ratio - wacc if ic_ratio > 0 else -wacc):.2f}%
"""
    
    if analysis_type == "Scenario Evaluation":
        specific_request = """
**Analysis Request:**
Provide a comprehensive evaluation of this scenario including:
1. Overall financial health assessment
2. Value creation potential (ROIC vs WACC analysis)
3. Key strengths and weaknesses
4. Sustainability of the business model
"""
    
    elif analysis_type == "Optimization Suggestions":
        specific_request = """
**Analysis Request:**
Suggest specific optimizations to improve value creation:
1. Which parameters should be prioritized for improvement?
2. What are realistic improvement targets?
3. What operational changes could drive these improvements?
4. Expected impact on enterprise value
"""
    
    elif analysis_type == "Risk Assessment":
        specific_request = """
**Analysis Request:**
Assess the risks in this scenario:
1. Sensitivity to key parameter changes
2. Market and operational risks
3. Financial sustainability concerns
4. Recommended risk mitigation strategies
"""
    
    elif analysis_type == "Comparative Analysis":
        specific_request = """
**Analysis Request:**
Compare this scenario to typical industry benchmarks (assume a general manufacturing/service industry if not specified):
1. How do these metrics compare to typical industry standards?
2. What percentile performance does this represent?
3. Which metrics are above/below industry average?
4. Recommendations for competitive positioning
"""
    
    elif analysis_type == "Custom Query":
        specific_request = f"""
**Analysis Request:**
{custom_query}
"""
    
    return base_context + specific_request + "\n\nProvide a clear, actionable analysis in markdown format. Respond in Japanese."


def analyze_with_gemini(prompt):
    """Analyze scenario using Gemini"""
    client = get_gemini_client()
    if not client:
        raise ValueError("Gemini client not available")
    
    return client.generate(prompt)


def analyze_with_claude(prompt):
    """Analyze scenario using Claude"""
    client = get_claude_client()
    if not client:
        raise ValueError("Claude client not available")
    
    return client.generate(prompt, max_tokens=2048)
