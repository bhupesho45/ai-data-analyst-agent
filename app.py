import streamlit as st
from agent import run_agent
import pandas as pd
import os
import ast

# =========================================
# PAGE CONFIG
# =========================================
st.set_page_config(
    page_title="AI Data Analyst Agent",
    page_icon="📊",
    layout="wide"
)

# =========================================
# CUSTOM CSS
# =========================================
st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.stTextInput input {
    border-radius: 10px;
    border: 1px solid #444;
    padding: 10px;
}

.stButton button {
    width: 100%;
    border-radius: 10px;
    background-color: #4CAF50;
    color: white;
    font-size: 16px;
    height: 3em;
}

.result-box {
    background-color: #1E1E1E;
    padding: 20px;
    border-radius: 12px;
    margin-top: 20px;
}

</style>
""", unsafe_allow_html=True)

# =========================================
# HEADER
# =========================================
st.title("📊 AI Data Analyst Agent")
st.caption("Groq + LangChain + MySQL + Pandas + Matplotlib")

# =========================================
# SIDEBAR
# =========================================
with st.sidebar:

    st.header("📌 Example Queries")

    st.markdown("""
    - Show all sales data
    - Top 5 products
    - Show highest sales
    - Plot category sales
    - Average mobile sales
    - Show laptop sales
    """)

# =========================================
# USER INPUT
# =========================================
query = st.text_input(
    "Ask your question:",
    placeholder="Example: Show top 5 products"
)

# =========================================
# RUN BUTTON
# =========================================
if st.button("🚀 Run Analysis"):

    if query:

        with st.spinner("Analyzing data..."):

            result = run_agent(query)

        # =========================================
        # RESULT SECTION
        # =========================================
        st.markdown("## 📄 AI Response")

        # -----------------------------------------
        # TRY TABLE VIEW
        # -----------------------------------------
        try:

            if isinstance(result, str):

                try:
                    parsed = ast.literal_eval(result)

                    if isinstance(parsed, list):

                        df = pd.DataFrame(parsed)

                        st.dataframe(
                            df,
                            use_container_width=True
                        )

                    else:
                        st.success(result)

                except:
                    st.success(result)

            else:

                df = pd.DataFrame(result)

                st.dataframe(
                    df,
                    use_container_width=True
                )

        except Exception as e:

            st.error(f"Display Error: {str(e)}")

        # =========================================
        # SHOW CHART
        # =========================================
        if os.path.exists("chart.png"):

            st.markdown("## 📊 Visualization")

            st.image(
                "chart.png",
                use_column_width=True
            )

            # DOWNLOAD BUTTON
            with open("chart.png", "rb") as file:

                st.download_button(
                    label="📥 Download Chart",
                    data=file,
                    file_name="chart.png",
                    mime="image/png"
                )