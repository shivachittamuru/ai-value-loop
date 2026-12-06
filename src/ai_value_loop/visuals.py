"""Plotly presentation helpers, independent of Streamlit."""
from __future__ import annotations
import math
import plotly.graph_objects as go
from .contracts import Policy

COLORS = {"Scale":"#23845d", "Optimize":"#3274b5", "Investigate":"#ac781b", "Reconsider":"#b35b62", "Insufficient data":"#808080"}


def quadrant_chart(rows: list[dict], policy: Policy) -> go.Figure:
    fig = go.Figure()
    plotted = [r for r in rows if r["ratio"] is not None and r["rating_position"] > 0]
    lo = min(0, min((r["ratio"] for r in plotted), default=0) - .2)
    hi = max(3, policy.economic_hurdle + .5, max((r["ratio"] for r in plotted), default=0) * 1.22)
    for x0, x1, y0, y1, name, color in [
        (-.35, 2.5, policy.economic_hurdle, hi, "INVESTIGATE", "rgba(172,120,27,.08)"),
        (2.5, 3.4, policy.economic_hurdle, hi, "SCALE", "rgba(35,132,93,.08)"),
        (-.35, 2.5, lo, policy.economic_hurdle, "RECONSIDER", "rgba(179,91,98,.07)"),
        (2.5, 3.4, lo, policy.economic_hurdle, "OPTIMIZE", "rgba(50,116,181,.08)"),
    ]:
        fig.add_shape(type="rect", x0=x0,x1=x1,y0=y0,y1=y1,fillcolor=color,line_width=0,layer="below")
        fig.add_annotation(x=(x0+x1)/2,y=y1 if y0>=policy.economic_hurdle else y0,text=name,showarrow=False,yanchor="top" if y0>=policy.economic_hurdle else "bottom",font=dict(size=12,color="#526579"),yshift=-5 if y0>=policy.economic_hurdle else 5)
    fig.add_vline(x=2.5, line_dash="dash", line_color="#8292a3")
    fig.add_hline(y=policy.economic_hurdle, line_dash="dash", line_color="#8292a3")
    # Cost controls bubble AREA through Plotly's sizemode; no jitter to conceal overlaps.
    sizes=[max(r["projected_cost"],1) for r in plotted]
    sizeref=2*max(sizes,default=1)/42**2
    for r in plotted:
        fig.add_trace(go.Scatter(x=[r["rating_position"]],y=[r["ratio"]],mode="markers+text",text=[r["short_name"]],
            textposition="top center" if r["workload_id"] in {"support","coding","sales"} else "bottom center",
            textfont=dict(size=12), name=r["name"],showlegend=False,
            marker=dict(size=[max(r["projected_cost"],1)],sizemode="area",sizeref=sizeref,sizemin=12,color=COLORS[r["quadrant"]],opacity=.80,line=dict(width=1.5,color="#ffffff")),
            customdata=[[r["workload_id"],r["period"],r["baseline_ratio"],r["projected_cost"],r["rating"],r["quadrant"],r["recommendation"]]],
            hovertemplate="<b>%{text}</b><br>Review: %{customdata[1]}<br>Current ratio: %{customdata[2]:.2f}×<br>Displayed ratio: %{y:.2f}×<br>Displayed cost: $%{customdata[3]:,.0f}<br>Recorded evidence: %{customdata[4]}<br>Quadrant: %{customdata[5]}<br>Action: %{customdata[6]}<extra></extra>"))
    fig.update_layout(height=480, margin=dict(l=45,r=25,t=20,b=55), dragmode="select", clickmode="event+select",
        xaxis=dict(title="Decision-relevant evidence rating (ordinal, not probability)",tickmode="array",tickvals=[0,1,2,3],ticktext=["Unknown","Weak","Partial","Strong"],range=[-.35,3.4],fixedrange=True,showgrid=False),
        yaxis=dict(title="Monthly economic benefit / recurring cost",range=[lo,hi],ticksuffix="×",gridcolor="rgba(130,146,163,.16)"),
        plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)")
    return fig
