"""
pages/dashboard.py — Insurer analysis dashboard.
Includes: KPIs, rating distribution, sentiment by product,
reviews per year, review length distribution, topic analysis, review browser.
"""

import streamlit as st
import pandas as pd
import numpy as np

from helpers import detect_categories


def render(df, **_):
    st.markdown("## Insurer analysis dashboard")

    insurers = sorted(df['assureur'].dropna().unique())
    c1, c2 = st.columns([3, 1])
    with c1:
        selected = st.selectbox(
            "Select insurer", insurers,
            index=insurers.index("Direct Assurance")
            if "Direct Assurance" in insurers else 0)
    with c2:
        view = st.radio("View", ["Overview", "Reviews"], horizontal=True)

    sub = df[df['assureur'] == selected]
    rated = sub.dropna(subset=['note'])

    has_sent = sub['sentiment'].notna() if 'sentiment' in sub.columns else pd.Series(False, index=sub.index)
    sent_sub = sub[has_sent]
    n_with_sent = len(sent_sub)

    avg = rated['note'].mean() if len(rated) > 0 else 0
    pos = ((sent_sub['sentiment'] == 'positive').sum() / max(n_with_sent, 1) * 100)
    neg = ((sent_sub['sentiment'] == 'negative').sum() / max(n_with_sent, 1) * 100)

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-value">{len(sub):,}</div>
            <div class="kpi-label">Total reviews</div></div>
        <div class="kpi-card"><div class="kpi-value">{avg:.2f}</div>
            <div class="kpi-label">Avg rating</div></div>
        <div class="kpi-card"><div class="kpi-value" style="color:#006a61">{pos:.0f}%</div>
            <div class="kpi-label">Positive</div></div>
        <div class="kpi-card"><div class="kpi-value" style="color:#ba1a1a">{neg:.0f}%</div>
            <div class="kpi-label">Negative</div></div>
        <div class="kpi-card"><div class="kpi-value">
            {int(sub['avis'].dropna().str.len().median())}</div>
            <div class="kpi-label">Median chars</div></div>
    </div>
    """, unsafe_allow_html=True)

    if view == "Overview":
        _overview(sub, rated, sent_sub)
    else:
        _reviews_browser(sub)


# ─────────────────────────────────────────────────────────────────────
def _overview(sub, rated, sent_sub):
    import plotly.graph_objects as go

    # ── Row 1: Rating distribution + Sentiment by product ──
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-title">Rating distribution</div>',
                    unsafe_allow_html=True)
        if len(rated) > 0:
            hist = rated['note'].value_counts().sort_index()
            colors = ['#ba1a1a', '#c8694b', '#43474e', '#006a61', '#131b2e']
            fig = go.Figure(go.Bar(
                x=hist.index, y=hist.values,
                marker_color=[colors[int(i)-1] for i in hist.index],
                text=hist.values, textposition='outside', textfont=dict(size=12)))
            fig.update_layout(
                height=300, margin=dict(l=30, r=20, t=10, b=30),
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(tickmode='array', tickvals=[1, 2, 3, 4, 5]),
                yaxis=dict(showgrid=True, gridcolor='#eceef0'))
            st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-title">Sentiment by product</div>',
                    unsafe_allow_html=True)
        if 'produit' in sub.columns and len(sent_sub) > 0:
            cross = (pd.crosstab(sent_sub['produit'], sent_sub['sentiment'],
                     normalize='index') * 100)
            top_p = sent_sub['produit'].value_counts().head(6).index
            cross = cross.reindex(top_p).dropna()
            if len(cross) > 0:
                fig2 = go.Figure()
                for sent, color in [('negative', '#ba1a1a'),
                                    ('neutral', '#c8694b'),
                                    ('positive', '#006a61')]:
                    if sent in cross.columns:
                        fig2.add_trace(go.Bar(
                            y=cross.index, x=cross[sent],
                            name=sent.capitalize(), marker_color=color,
                            orientation='h',
                            text=[f"{v:.0f}%" for v in cross[sent]],
                            textposition='inside'))
                fig2.update_layout(
                    barmode='stack', height=300,
                    margin=dict(l=10, r=20, t=10, b=30),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    legend=dict(orientation='h', y=-0.15))
                st.plotly_chart(fig2, use_container_width=True)

    # ── Row 2: Reviews per year + Review length distribution ──
    c3, c4 = st.columns(2)

    with c3:
        st.markdown('<div class="section-title">Reviews per year</div>',
                    unsafe_allow_html=True)
        if 'date_publication' in sub.columns:
            dates = pd.to_datetime(sub['date_publication'], errors='coerce')
            yearly = dates.dt.year.value_counts().sort_index()
            yearly = yearly[yearly.index >= 2015]
            if len(yearly) > 0:
                fig3 = go.Figure()
                fig3.add_trace(go.Scatter(
                    x=yearly.index, y=yearly.values,
                    mode='lines+markers',
                    line=dict(color='#006a61', width=2),
                    marker=dict(size=7),
                    fill='tozeroy',
                    fillcolor='rgba(0, 106, 97, 0.1)'))
                fig3.update_layout(
                    height=280, margin=dict(l=30, r=20, t=10, b=30),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    xaxis=dict(dtick=1),
                    yaxis=dict(showgrid=True, gridcolor='#eceef0'))
                st.plotly_chart(fig3, use_container_width=True)

    with c4:
        st.markdown('<div class="section-title">Review length distribution</div>',
                    unsafe_allow_html=True)
        lengths = sub['avis'].dropna().str.len()
        if len(lengths) > 0:
            median_len = int(lengths.median())
            fig4 = go.Figure()
            fig4.add_trace(go.Histogram(
                x=lengths, nbinsx=40,
                marker_color='#131b2e',
                opacity=0.8))
            fig4.add_vline(
                x=median_len, line_dash="dash", line_color="#c8694b",
                annotation_text=f"Median: {median_len}",
                annotation_position="top right")
            fig4.update_layout(
                height=280, margin=dict(l=30, r=20, t=10, b=30),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(title='Characters',
                           showgrid=True, gridcolor='#eceef0'),
                yaxis=dict(title='Count',
                           showgrid=True, gridcolor='#eceef0'))
            st.plotly_chart(fig4, use_container_width=True)

    # ── Row 3: Category / topic analysis ──
    st.markdown('<div class="section-title">Topic analysis (sampled)</div>',
                unsafe_allow_html=True)
    sample = sub.sample(min(300, len(sub)), random_state=42)
    cat_data = {}
    for _, row in sample.iterrows():
        cats = detect_categories(
            str(row.get('avis', '')) + ' ' + str(row.get('avis_en', '')))
        m = cats[0][0]
        if m not in cat_data:
            cat_data[m] = {'count': 0, 'pos': 0, 'neg': 0}
        cat_data[m]['count'] += 1
        s = row.get('sentiment', '')
        if s == 'positive':
            cat_data[m]['pos'] += 1
        elif s == 'negative':
            cat_data[m]['neg'] += 1

    if cat_data:
        cdf = pd.DataFrame([{
            'Category': c, 'Count': d['count'],
            'Positive %': d['pos'] / max(d['count'], 1) * 100,
            'Negative %': d['neg'] / max(d['count'], 1) * 100}
            for c, d in sorted(cat_data.items(), key=lambda x: -x[1]['count'])])
        st.dataframe(
            cdf.style.format({'Positive %': '{:.0f}%', 'Negative %': '{:.0f}%'})
            .bar(subset=['Positive %'], color='#d1fae5', vmin=0, vmax=100)
            .bar(subset=['Negative %'], color='#fee2e2', vmin=0, vmax=100),
            use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────────────────────────────
def _reviews_browser(sub):
    st.markdown('<div class="section-title">Review browser</div>',
                unsafe_allow_html=True)
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        f_sent = st.multiselect("Sentiment",
                                ['positive', 'neutral', 'negative'],
                                default=['positive', 'neutral', 'negative'])
    with fc2:
        f_stars = st.slider("Stars", 1, 5, (1, 5))
    with fc3:
        f_kw = st.text_input("Keyword", placeholder="sinistre, prix...")

    filt = sub.copy()
    if 'sentiment' in filt.columns:
        filt = filt[filt['sentiment'].isin(f_sent)]
    if 'note' in filt.columns:
        filt = filt[filt['note'].between(f_stars[0], f_stars[1])]
    if f_kw.strip():
        filt = filt[filt['avis'].fillna('').str.contains(f_kw, case=False,
                                                          na=False)]
    st.caption(f"{len(filt):,} reviews match")

    for _, row in filt.head(15).iterrows():
        s = row.get('sentiment', 'neutral') if pd.notna(row.get('sentiment')) else 'neutral'
        stars = f"{int(row['note'])}★" if pd.notna(row.get('note')) else ""
        cats = detect_categories(
            str(row.get('avis', '')) + ' ' + str(row.get('avis_en', '')))
        badges = ''.join(
            f'<span class="badge badge-indigo">{c}</span>' for c, _ in cats[:2])
        st.markdown(f"""
        <div class="review-card {s}">
            <div class="review-meta">{stars} · <strong>{s}</strong> ·
                {row.get('produit','')}{badges}</div>
            <div class="review-text">{str(row.get('avis',''))[:350]}</div>
        </div>""", unsafe_allow_html=True)
