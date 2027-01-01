import json
import time
import altair as alt
import pandas as pd
import streamlit as st
from google import genai

st.title("📊 Data Analyst AI Agent")
st.caption("Demo: Cookie Cats A/B test. Try: average / count / sum / max of a column, grouped by another column")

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
    st.altair_chart(shade + glow + line, use_container_width=True)

def gradient_bars(result):
    data = pd.DataFrame({"Group": result.index.astype(str), "Value": result.values})
    colors = [("#8C6D1F", "#F5D76E"), ("#064635", "#2FA87A")]
    layers = []
    for i in range(len(data)):
        dark, light = colors[i % 2]
        layers.append(alt.Chart(data.iloc[[i]]).mark_bar(
            cornerRadiusTopLeft=10, cornerRadiusTopRight=10,
            color=alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                stops=[alt.GradientStop(color=dark, offset=0),
                       alt.GradientStop(color=light, offset=1)])
        ).encode(
            x=alt.X("Group:N", title=None, sort=list(data["Group"]), axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Value:Q", title=None),
            tooltip=["Group", "Value"]))
    st.altair_chart(alt.layer(*layers), use_container_width=True)

question = st.text_input("Ask a question", "Which version has better 7 day retention?", max_chars=200)
st.session_state.setdefault("count", 0)

if st.button("Analyze"):
    if st.session_state.count >= 500:
        st.warning("Demo limit reached.")
        st.stop()
    st.session_state.count += 1

    base = (
        f"Columns: {df.dtypes.to_dict()}. Question: {question}. Return JSON with keys: "
        "group (column or null), column, agg (mean, sum, count, median, max), "
        "filter_column (or null), filter_op (==, >, >=, <, <=), filter_value.")
    prompt = base

    for attempt in range(1, 4):
        reply = ""
        try:
            reply = ask(prompt, True)
            plan = json.loads(reply)
            if isinstance(plan, list):
                plan = plan[0]
            plan = {k: (None if v in ("null", "") else v) for k, v in plan.items()}
            col, agg, group = plan.get("column"), plan["agg"], plan.get("group")
            if agg == "count" and (col not in df.columns or col == group):
                col = next(c for c in df.columns if c != group)
            data = df
            f = plan.get("filter_column")
            if f:
                ops = {"==": "eq", ">": "gt", ">=": "ge", "<": "lt", "<=": "le"}
                data = data[getattr(data[f], ops[plan["filter_op"]])(plan["filter_value"])]
            if group:
                result = data.groupby(group)[col].agg(agg)
            else:
                result = pd.Series({col: data[col].agg(agg)})
            if agg == "mean" and df[col].dtype == bool:
                result = (result * 100).round(2)
            break
        except Exception as e:
            st.info(f"Attempt {attempt} failed, agent is correcting the plan...")
            prompt = f"{base} Your previous reply: {reply}. It failed with: {e!r}. Fix it."
    else:
        st.error("I couldn't answer that. Try a simpler question.")
        st.stop()

    st.write(result)
    if group and len(result) <= 20:
        gradient_bars(result)
    try:
        st.write(ask(f"Question: {question}. Calculation: {plan}. Result: {result.to_dict()}. "
                     "Answer in 2 short sentences."))
    except Exception:
        st.warning("Summary is unavailable right now. The result above is still valid.")
