import json
import time
import altair as alt
import pandas as pd
import streamlit as st
from google import genai

st.title("📊 Data Analyst AI Agent")
st.caption("Demo dataset: Cookie Cats A/B test")

file = st.file_uploader("Upload your CSV", type="csv")
df = pd.read_csv(file if file else "cookie_cats.csv")
st.write(f"Rows: {len(df):,} | Columns: {len(df.columns)}")
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

def ask(prompt, as_json=False):
    config = {"response_mime_type": "application/json"} if as_json else None
    models = ["gemini-3.5-flash-lite", "gemini-3.6-flash"]
    for attempt in range(4):
        try:
            return client.models.generate_content(
                model=models[attempt % 2], contents=prompt, config=config).text
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2)

st.dataframe(df.head())
question = st.text_input("Ask a question", "Which version has better 7 day retention?", max_chars=200)

st.session_state.setdefault("count", 0)
if st.button("Analyze"):
    if st.session_state.count >= 100:
        st.warning("Demo limit reached.")
        st.stop()
    st.session_state.count += 1
    try:
        plan = json.loads(ask(
            f"Columns: {df.dtypes.to_dict()}. Question: {question}. Return JSON with keys: "
            "group (column or null), column, agg (mean, sum, count, median, max), "
            "filter_column (or null), filter_op (==, >, >=, <, <=), filter_value.", True))
        if isinstance(plan, list):
            plan = plan[0]
        plan = {k: (None if v in ("null", "") else v) for k, v in plan.items()}
        if plan["agg"] == "count" and (plan.get("column") not in df.columns or plan.get("column") == plan.get("group")):
            plan["column"] = df.columns[0]
        data = df
        f = plan.get("filter_column")
        if f:
            ops = {"==": "eq", ">": "gt", ">=": "ge", "<": "lt", "<=": "le"}
            data = data[getattr(data[f], ops[plan["filter_op"]])(plan["filter_value"])]
        col, agg, group = plan["column"], plan["agg"], plan.get("group")
        if group:
            result = data.groupby(group)[col].agg(agg)
        else:
            result = pd.Series({col: data[col].agg(agg)})
        if agg == "mean" and df[col].dtype == bool:
            result = (result * 100).round(2)
        st.write(result)
        if group and len(result) <= 20:
            chart_df = pd.DataFrame({"Group": result.index.astype(str), "Value": result.values})
            st.altair_chart(alt.Chart(chart_df).mark_bar(
                cornerRadiusTopLeft=8, cornerRadiusTopRight=8, size=90
            ).encode(
                x=alt.X("Group:N", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Value:Q", title=None),
                color=alt.Color("Group:N", legend=None,
                                scale=alt.Scale(range=["#A9E4FF", "#C0C0C0"])),
                tooltip=["Group", "Value"]
            ), use_container_width=True)
        st.write(ask(f"Question: {question}. Calculation: {plan}. Result: {result.to_dict()}. "
                     "Answer in 2 short sentences."))
    except Exception as e:
        st.error(f"I couldn't answer that. ({type(e).__name__}: {e})")
