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
if "sum_gamerounds" in df.columns:
    wave = df[df["sum_gamerounds"] <= 100].groupby("sum_gamerounds").size().reset_index(name="players")
    base = alt.Chart(wave).encode(
        x=alt.X("sum_gamerounds:Q", title="Game rounds", axis=alt.Axis(grid=False)),
        y=alt.Y("players:Q", title=None, axis=alt.Axis(grid=False)))
    shade = base.mark_area(interpolate="monotone", color=alt.Gradient(
        gradient="linear", x1=1, x2=1, y1=1, y2=0,
        stops=[alt.GradientStop(color="rgba(230,211,173,0)", offset=0),
               alt.GradientStop(color="rgba(230,211,173,0.6)", offset=1)]))
    glow = base.mark_line(interpolate="monotone", color="#E6D3AD", strokeWidth=10, opacity=0.2)
    line = base.mark_line(interpolate="monotone", color="#FFF1CC", strokeWidth=2.5)
    st.subheader("Players by Game Rounds")
    colors = [("#8B6B3F", "#F0DFC0"), ("#3B1F12", "#A8775A")]
            layers = []
            for i, name in enumerate(chart_df["Group"]):
                dark, light = colors[i % 2]
                layers.append(alt.Chart(chart_df.iloc[[i]]).mark_bar(
                    cornerRadiusTopLeft=10, cornerRadiusTopRight=10, size=90,
                    color=alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                        stops=[alt.GradientStop(color=dark, offset=0),
                               alt.GradientStop(color=light, offset=1)])
                ).encode(
                    x=alt.X("Group:N", title=None, sort=list(chart_df["Group"]),
                            axis=alt.Axis(labelAngle=0)),
                    y=alt.Y("Value:Q", title=None),
                    tooltip=["Group", "Value"]))
            st.altair_chart(alt.layer(*layers), use_container_width=True)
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
                                scale=alt.Scale(range=["#E6D3AD", "#800020"])),
                tooltip=["Group", "Value"]
            ), use_container_width=True)
        st.write(ask(f"Question: {question}. Calculation: {plan}. Result: {result.to_dict()}. "
                     "Answer in 2 short sentences."))
    except Exception as e:
        st.error(f"I couldn't answer that. ({type(e).__name__}: {e})")
