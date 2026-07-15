import plotly.graph_objects as go


def plot_match_gauge(score):
    if score >= 70:
        bar_color = "#86efac"
    elif score >= 40:
        bar_color = "#fcd34d"
    else:
        bar_color = "#fca5a5"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%"},
            gauge={"axis": {"range": [0, 100]}, "bar": {"color": bar_color}},
            title={"text": "Overall Match Score"},
        )
    )
    return fig


def plot_skills_chart(matched, missing):
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Matched", x=["Skills"], y=[len(matched)], marker_color="#86efac"))
    fig.add_trace(go.Bar(name="Missing", x=["Skills"], y=[len(missing)], marker_color="#fca5a5"))
    fig.update_layout(title="Matched vs Missing Skills", barmode="group")
    return fig