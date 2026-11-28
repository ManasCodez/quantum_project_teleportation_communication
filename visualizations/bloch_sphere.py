import numpy as np
import plotly.graph_objects as go
from core.metrics import bloch_vector


def bloch_sphere(rho, title="Quantum state", color="#56e4dc"):
    vector = bloch_vector(rho)
    u, v = np.mgrid[0:2*np.pi:44j, 0:np.pi:28j]
    fig = go.Figure(go.Surface(x=np.cos(u)*np.sin(v), y=np.sin(u)*np.sin(v), z=np.cos(v),
        opacity=.10, colorscale=[[0, "#657ce1"], [1, "#657ce1"]], showscale=False,
        hoverinfo="skip", lighting=dict(ambient=1)))
    t = np.linspace(0, 2*np.pi, 120)
    for x, y, z in [(np.cos(t), np.sin(t), np.zeros_like(t)),
                    (np.cos(t), np.zeros_like(t), np.sin(t)),
                    (np.zeros_like(t), np.cos(t), np.sin(t))]:
        fig.add_trace(go.Scatter3d(x=x, y=y, z=z, mode="lines", line=dict(color="#34466c", width=2), hoverinfo="skip"))
    for axis, labels in enumerate([("|−⟩", "|+⟩"), ("|−i⟩", "|+i⟩"), ("|1⟩", "|0⟩")]):
        coords = np.zeros((3, 2)); coords[axis] = [-1.18, 1.18]
        fig.add_trace(go.Scatter3d(x=coords[0], y=coords[1], z=coords[2], mode="lines+text",
            text=labels, textfont=dict(color="#b2bfd9", size=12), line=dict(color="#485679", width=3), hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=[0, vector[0]], y=[0, vector[1]], z=[0, vector[2]], mode="lines+markers",
        marker=dict(size=[3, 6], color=color), line=dict(color=color, width=8),
        hovertemplate="x=%{x:.3f}<br>y=%{y:.3f}<br>z=%{z:.3f}<extra></extra>"))
    length = np.linalg.norm(vector)
    if length > 1e-8:
        fig.add_trace(go.Cone(x=[vector[0]*.91], y=[vector[1]*.91], z=[vector[2]*.91],
            u=[vector[0]/length], v=[vector[1]/length], w=[vector[2]/length], sizemode="absolute",
            sizeref=.17, anchor="tail", colorscale=[[0, color], [1, color]], showscale=False, hoverinfo="skip"))
    axes = dict(visible=False, range=[-1.4, 1.4])
    fig.update_layout(title=dict(text=title, font=dict(size=16, color="#e6edf7")),
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", showlegend=False, height=390,
        margin=dict(l=0, r=0, t=40, b=0), uirevision="keep-camera",
        scene=dict(xaxis=axes, yaxis=axes, zaxis=axes, aspectmode="cube", bgcolor="rgba(0,0,0,0)",
                   camera=dict(eye=dict(x=1.65, y=1.65, z=1.05))))
    return fig
