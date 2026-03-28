"""
pages/summary.py — NLP-generated insurer summaries with topic breakdown.
"""

import streamlit as st
import pandas as pd
import numpy as np

from helpers import detect_categories
from loaders import generate_answer


def render(df, **_):
    st.markdown("## Insurer summary — NLP-generated analysis")
    st.caption("Select an insurer to generate an automatic NLP summary of customer "
               "reviews, with topic breakdown and sentiment analysis.")

    insurers = sorted(df['assureur'].dropna().unique())
    c1, c2 = st.columns([3, 1])
    with c1:
        selected = st.selectbox(
            "Select insurer", insurers,
            index=(insurers.index("Direct Assurance")
                   if "Direct Assurance" in insurers else 0),
            key="summary_insurer")
    with c2:
        n_reviews = st.selectbox("Reviews to analyze", [20, 50, 100, 200], index=1)

    if st.button("Generate summary"):
        sub = df[df['assureur'] == selected].copy()
        rated = sub.dropna(subset=['note'])

        # ── KPIs ──
        avg = rated['note'].mean() if len(rated) > 0 else 0
        n_total = len(sub)
        pos_pct = ((sub['sentiment'] == 'positive').mean() * 100
                   if 'sentiment' in sub.columns else 0)
        neg_pct = ((sub['sentiment'] == 'negative').mean() * 100
                   if 'sentiment' in sub.columns else 0)
        neu_pct = ((sub['sentiment'] == 'neutral').mean() * 100
                   if 'sentiment' in sub.columns else 0)

        st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi-card"><div class="kpi-value">{n_total:,}</div>
                <div class="kpi-label">Total reviews</div></div>
            <div class="kpi-card"><div class="kpi-value">{avg:.2f}/5</div>
                <div class="kpi-label">Avg rating</div></div>
            <div class="kpi-card"><div class="kpi-value" style="color:#006a61">{pos_pct:.0f}%</div>
                <div class="kpi-label">Positive</div></div>
            <div class="kpi-card"><div class="kpi-value" style="color:#c8694b">{neu_pct:.0f}%</div>
                <div class="kpi-label">Neutral</div></div>
            <div class="kpi-card"><div class="kpi-value" style="color:#ba1a1a">{neg_pct:.0f}%</div>
                <div class="kpi-label">Negative</div></div>
        </div>
        """, unsafe_allow_html=True)

        # ── Topic breakdown ──
        st.markdown('<div class="section-title">Topic breakdown</div>',
                    unsafe_allow_html=True)
        sample_for_cats = sub.sample(min(300, len(sub)), random_state=42)
        cat_agg = {}
        for _, row in sample_for_cats.iterrows():
            cats = detect_categories(
                str(row.get('avis', '')) + ' ' + str(row.get('avis_en', '')))
            main_cat = cats[0][0]
            if main_cat not in cat_agg:
                cat_agg[main_cat] = {'count': 0, 'stars': [], 'pos': 0, 'neg': 0}
            cat_agg[main_cat]['count'] += 1
            if pd.notna(row.get('note')):
                cat_agg[main_cat]['stars'].append(row['note'])
            if row.get('sentiment') == 'positive':
                cat_agg[main_cat]['pos'] += 1
            if row.get('sentiment') == 'negative':
                cat_agg[main_cat]['neg'] += 1

        cat_df = pd.DataFrame([{
            'Topic': c, 'Count': d['count'],
            'Avg Stars': f"{np.mean(d['stars']):.1f}" if d['stars'] else 'N/A',
            'Positive %': f"{d['pos']/max(d['count'],1)*100:.0f}%",
            'Negative %': f"{d['neg']/max(d['count'],1)*100:.0f}%",
        } for c, d in sorted(cat_agg.items(), key=lambda x: -x[1]['count'])])
        st.dataframe(cat_df, use_container_width=True, hide_index=True)

        # ── Sample reviews for LLM context ──
        sample_reviews = []
        for sent_type in ['positive', 'negative', 'neutral']:
            sent_sub = (sub[sub['sentiment'] == sent_type]
                        if 'sentiment' in sub.columns else sub)
            n_sample = min(n_reviews // 3, len(sent_sub))
            if n_sample > 0:
                for _, row in sent_sub.sample(n_sample, random_state=42).iterrows():
                    stars_str = (f"{int(row['note'])}/5"
                                 if pd.notna(row.get('note')) else "N/A")
                    review_text = str(
                        row.get('avis_en', row.get('avis', '')))[:200]
                    sample_reviews.append(
                        f"[{stars_str}, {sent_type}] {review_text}")

        # ── LLM-generated summary ──
        st.markdown('<div class="section-title">AI-generated summary</div>',
                    unsafe_allow_html=True)

        stats_ctx = (
            f"Insurer: {selected}\n"
            f"Total reviews: {n_total}, Average rating: {avg:.2f}/5\n"
            f"Sentiment split: {pos_pct:.0f}% positive, {neu_pct:.0f}% neutral, "
            f"{neg_pct:.0f}% negative\n"
            f"Top topics: {', '.join(cat_df['Topic'].head(5).tolist())}\n"
        )

        system_prompt = (
            "You are an expert insurance analyst writing a professional summary. "
            "Write in clear, structured English. Use specific details from the reviews. "
            "Structure: 1) Overall assessment, 2) Key strengths, "
            "3) Main complaints, 4) Topic-specific insights. "
            "Be balanced and cite concrete patterns."
        )

        user_prompt = (
            f"Write a comprehensive summary of customer reviews for {selected}.\n\n"
            f"STATISTICS:\n{stats_ctx}\n"
            f"SAMPLE REVIEWS ({len(sample_reviews)} reviews):\n"
            + "\n".join(sample_reviews)
        )

        with st.spinner("Generating NLP summary..."):
            summary = generate_answer(user_prompt, max_tokens=2048,
                                      system_prompt=system_prompt)

        st.markdown(f"""
        <div class="summary-block">
            <h4>Summary for {selected}</h4>
            {summary}
        </div>
        """, unsafe_allow_html=True)

        with st.expander(
                f"Sample reviews used for generation ({len(sample_reviews)})"):
            for i, rev in enumerate(sample_reviews[:10], 1):
                st.markdown(
                    f'<div class="source-card"><strong>{i}.</strong> {rev}</div>',
                    unsafe_allow_html=True)
