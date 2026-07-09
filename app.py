import streamlit as st
import plotly.express as px
from agent import run_agent_pipeline
import os

st.set_page_config(page_title="BiteSized AI Analytics", layout="wide")
st.title("🍔 BiteSized AI — Cafe Data Analyst")
st.caption("Ask questions about your sales trends, item distributions, or revenue in plain language.")

if not os.path.exists("cafe.db"):
    import database
    database.init_db()

user_query = st.text_input(
    "Enter your analysis request:", 
    placeholder="e.g., Show me total revenue grouped by item_name"
)

if user_query:
    with st.spinner("Agent running calculations and verifying SQL queries..."):
        try:
            data_df, executed_sql = run_agent_pipeline(user_query)
            
            if data_df.empty:
                st.warning("Query executed successfully, but no matching rows were found.")
            else:
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.subheader("📋 Extracted Insight Dataset")
                    st.dataframe(data_df, use_container_width=True)
                    st.code(f"Executed Query:\n{executed_sql}", language="sql")
                
                with col2:
                    st.subheader("📊 Dynamic BI Chart Visualization")
                    
                    cols = list(data_df.columns)
                    numeric_cols = data_df.select_dtypes(include=['number']).columns.tolist()
                    text_cols = data_df.select_dtypes(include=['object']).columns.tolist()
                    
                    if len(cols) >= 2 and len(numeric_cols) >= 1:
                        x_axis = text_cols[0] if text_cols else cols[0]
                        y_axis = numeric_cols[0]
                        
                        if "date" in x_axis.lower():
                            fig = px.line(data_df, x=x_axis, y=y_axis, title="Metrics Over Time", markers=True)
                        elif "item" in x_axis.lower() or "category" in x_axis.lower():
                            fig = px.bar(data_df, x=x_axis, y=y_axis, color=x_axis, title="Category Comparison Breakdown")
                        else:
                            fig = px.pie(data_df, names=x_axis, values=y_axis, title="Proportion Contribution Distribution")
                        
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Single numeric indicator value returned. Chart plotting skipped.")
                        
        except Exception as e:
            st.error(f"Execution Error encountered: {e}")
