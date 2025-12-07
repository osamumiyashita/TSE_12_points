"""
Example: AI-Powered Scenario Analysis
Demonstrates how to integrate Gemini and Claude APIs into the GCC9BOX application
"""

import streamlit as st
from api_config import get_gemini_client, get_claude_client, api_config


def ai_scenario_analyzer():
    """AI-powered scenario analysis feature"""
    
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
    
    # Input area for scenario data
    st.subheader("Scenario Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        revenue = st.number_input("Revenue (Million)", value=1000.0)
        nopat_margin = st.number_input("NOPAT Margin (%)", value=10.0)
        ic_s_ratio = st.number_input("IC/S Ratio", value=0.5)
    
    with col2:
        wacc = st.number_input("WACC (%)", value=8.0)
        growth_rate = st.number_input("Growth Rate (%)", value=5.0)
        years = st.number_input("Projection Years", value=5, min_value=1, max_value=20)
    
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
            revenue=revenue,
            nopat_margin=nopat_margin,
            ic_s_ratio=ic_s_ratio,
            wacc=wacc,
            growth_rate=growth_rate,
            years=years,
            custom_query=custom_query if analysis_type == "Custom Query" else None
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
                
                # Option to save analysis
                if st.button("💾 Save Analysis to Scenario"):
                    st.success("Analysis saved! (Implementation needed)")
                    
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
                st.info("Please check your API key configuration and internet connection.")


def create_analysis_prompt(analysis_type, revenue, nopat_margin, ic_s_ratio, 
                          wacc, growth_rate, years, custom_query=None):
    """Create a detailed prompt for AI analysis"""
    
    base_context = f"""
You are a financial analyst expert. Analyze the following business scenario:

**Financial Parameters:**
- Revenue: ${revenue:.2f} million
- NOPAT Margin: {nopat_margin:.2f}%
- IC/S Ratio (Invested Capital to Sales): {ic_s_ratio:.2f}
- WACC (Weighted Average Cost of Capital): {wacc:.2f}%
- Expected Growth Rate: {growth_rate:.2f}%
- Projection Period: {years} years

**Calculated Metrics:**
- NOPAT: ${revenue * nopat_margin / 100:.2f} million
- Invested Capital: ${revenue * ic_s_ratio:.2f} million
- ROIC: {(nopat_margin / ic_s_ratio):.2f}%
- Economic Spread: {(nopat_margin / ic_s_ratio - wacc):.2f}%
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
Compare this scenario to industry benchmarks:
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
    
    return base_context + specific_request + "\n\nProvide a clear, actionable analysis in markdown format."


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


# Example: Streaming response for real-time analysis
def ai_scenario_analyzer_streaming():
    """AI-powered scenario analysis with streaming responses"""
    
    st.header("🤖 AI Scenario Analysis (Streaming)")
    
    # Similar setup as above...
    # When analyzing:
    
    if st.button("🔍 Analyze with Streaming"):
        placeholder = st.empty()
        full_response = ""
        
        client = get_gemini_client()  # or get_claude_client()
        
        # For Gemini streaming
        response = client.generate_stream("Your prompt here")
        
        for chunk in response:
            full_response += chunk.text
            placeholder.markdown(full_response + "▌")
        
        placeholder.markdown(full_response)


if __name__ == "__main__":
    st.set_page_config(page_title="AI Scenario Analysis", page_icon="🤖", layout="wide")
    ai_scenario_analyzer()
