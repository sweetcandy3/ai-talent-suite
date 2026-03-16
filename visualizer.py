import streamlit as st
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import plotly.graph_objects as go

def generate_skill_cloud(skills):
    if not skills: return
    wc = WordCloud(width=1000, height=400, background_color="#0e1117", 
                  colormap="spring").generate(" ".join(skills))
    fig, ax = plt.subplots()
    ax.imshow(wc, interpolation='bilinear')
    ax.axis("off")
    st.pyplot(fig)

def generate_radar_chart(data, candidate_name):
    categories = list(data.keys())
    required = [v['required'] for v in data.values()]
    candidate = [v['candidate'] for v in data.values()]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=required, theta=categories, fill='toself', name='Requirement',
        line_color='rgba(255, 75, 75, 0.6)'
    ))
    fig.add_trace(go.Scatterpolar(
        r=candidate, theta=categories, fill='toself', name='Candidate',
        line_color='rgba(0, 255, 127, 0.9)'
    ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
        showlegend=True, template="plotly_dark",
        title=f"Gap Analysis: {candidate_name}"
    )
    st.plotly_chart(fig, use_container_width=True)