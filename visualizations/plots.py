import plotly.express as px


def line_chart(frame, x="strength", y="fidelity", color="model", title="Noise response"):
    fig = px.line(frame, x=x, y=y, color=color, markers=True, title=title,
                  template="plotly_dark", color_discrete_sequence=["#56e4dc", "#ad92ff", "#ffb568", "#fc7b9c", "#73b4ff", "#a4df9a"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#101a2d", legend_title_text="",
                      margin=dict(l=20, r=20, t=50, b=30), height=390)
    return fig
