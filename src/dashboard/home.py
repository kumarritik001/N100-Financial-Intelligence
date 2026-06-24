import streamlit as st

st.set_page_config(
    page_title="N100 Financial Intelligence",
    page_icon="📈",
    layout="wide"
)

st.title("📈 N100 Financial Intelligence Platform")

st.markdown("""
### Capstone Project Dashboard

A Financial Intelligence Platform for Nifty 100 companies.

### Modules

✅ Company Analysis

✅ Investment Screener

✅ Sector Intelligence

✅ Peer Comparison

✅ Alerts Center

✅ Report Export
""")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.info("Company Analysis")
    st.write("Detailed company financial insights")

with col2:
    st.info("Investment Screener")
    st.write("Filter companies based on financial criteria")

col3, col4 = st.columns(2)

with col3:
    st.info("Sector Intelligence")
    st.write("Sector-level performance analytics")

with col4:
    st.info("Peer Comparison")
    st.write("Compare companies with sector peers")

st.divider()

st.success("N100 Financial Intelligence Dashboard Ready")