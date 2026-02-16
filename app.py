import streamlit as st
import pandas as pd
import google.generativeai as genai
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv

# ----------------------------
# Load API Key
# ----------------------------
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    st.error("Please set your GOOGLE_API_KEY in .env file")
    st.stop()

genai.configure(api_key=GOOGLE_API_KEY)

# ----------------------------
# Verify Available Models
# ----------------------------
models = genai.list_models()

# ----------------------------
# Initialize Gemini Model
# ----------------------------
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    google_api_key=GOOGLE_API_KEY
)

# ----------------------------
# Prompt Templates
# ----------------------------
templates = {
    "balance_sheet": PromptTemplate(
        input_variables=["data"],
        template="""
        You are a financial analyst.

        Analyze the following Balance Sheet data:
        {data}

        Provide:
        - Total Assets analysis
        - Liabilities overview
        - Equity insights
        - Financial health summary
        """
    ),
    "profit_loss": PromptTemplate(
        input_variables=["data"],
        template="""
        You are a financial analyst.

        Analyze the following Profit and Loss statement:
        {data}

        Provide:
        - Revenue trends
        - Expense analysis
        - Net Profit insights
        - Profitability summary
        """
    ),
    "cash_flow": PromptTemplate(
        input_variables=["data"],
        template="""
        You are a financial analyst.

        Analyze the following Cash Flow statement:
        {data}

        Provide:
        - Operating activities insights
        - Investing activities insights
        - Financing activities insights
        - Overall liquidity summary
        """
    )
}

# ----------------------------
# File Upload Function
# ----------------------------
def upload_files():
    balance_sheet = st.file_uploader("Upload Balance Sheet", type=["csv", "xlsx"])
    profit_loss = st.file_uploader("Upload Profit & Loss", type=["csv", "xlsx"])
    cash_flow = st.file_uploader("Upload Cash Flow", type=["csv", "xlsx"])

    return balance_sheet, profit_loss, cash_flow

# ----------------------------
# Load File Function
# ----------------------------
def load_file(file):
    if file is None:
        return None

    if file.name.endswith(".csv"):
        return pd.read_csv(file)
    elif file.name.endswith(".xlsx"):
        return pd.read_excel(file)
    else:
        return None

# ----------------------------
# Generate Summary
# ----------------------------
def generate_summary(data, doc_type):
    if data is None:
        return "No data provided."

    data_dict = data.to_dict()

    prompt = templates[doc_type].format(data=str(data_dict))

    response = llm.invoke(prompt)

    return response.content

# ----------------------------
# Visualization Function
# ----------------------------
def create_visualization(data, title):
    if data is None:
        return

    st.subheader(title)
    st.write(data)

    numeric_data = data.select_dtypes(include=["number"])

    if not numeric_data.empty:
        st.line_chart(numeric_data)

# ----------------------------
# Streamlit UI
# ----------------------------
st.title("📊 AI Financial Statement Analyzer")

balance_sheet_file, profit_loss_file, cash_flow_file = upload_files()

if st.button("Generate Reports"):

    with st.spinner("Analyzing Financial Data..."):

        bs_data = load_file(balance_sheet_file)
        pl_data = load_file(profit_loss_file)
        cf_data = load_file(cash_flow_file)

        # Balance Sheet
        if bs_data is not None:
            st.header("Balance Sheet Summary")
            bs_summary = generate_summary(bs_data, "balance_sheet")
            st.write(bs_summary)
            create_visualization(bs_data, "Balance Sheet Visualization")

        # Profit & Loss
        if pl_data is not None:
            st.header("Profit & Loss Summary")
            pl_summary = generate_summary(pl_data, "profit_loss")
            st.write(pl_summary)
            create_visualization(pl_data, "Profit & Loss Visualization")

        # Cash Flow
        if cf_data is not None:
            st.header("Cash Flow Summary")
            cf_summary = generate_summary(cf_data, "cash_flow")
            st.write(cf_summary)
            create_visualization(cf_data, "Cash Flow Visualization")
