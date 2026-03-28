"""
pages/semantic_search.py — Search reviews by meaning using sentence-transformers.
"""

import streamlit as st
import pandas as pd

from helpers import detect_categories, semantic_retrieve


def render(df, **_):
    st.markdown("## Semantic search")
    st.caption("Search reviews by meaning, not keywords — powered by "
               "sentence-transformers (MiniLM-L6).")

    query = st.text_input(
        "", placeholder="Ex: terrible customer service, waited months "
                        "for reimbursement")
    c1, c2 = st.columns(2)
    with c1:
        top_k = st.slider("Results", 3, 20, 5)
    with c2:
        f_ins = st.multiselect("Filter insurer (optional)",
                               sorted(df['assureur'].dropna().unique()))

    if st.button("Search") and query.strip():
        top, scores = semantic_retrieve(
            query, df, top_k=top_k,
            insurer_filter=f_ins if f_ins else None)

        for rank, idx in enumerate(top, 1):
            row = df.iloc[idx]
            s = scores[idx]
            stars = (f"{int(row['note'])}★"
                     if pd.notna(row.get('note')) else "")
            sent = row.get('sentiment', '')
            cats = detect_categories(
                str(row.get('avis', '')) + ' ' + str(row.get('avis_en', '')))
            badges = ''.join(
                f'<span class="badge badge-sky">{c}</span>'
                for c, _ in cats[:2])
            with st.expander(
                    f"#{rank} · {stars} · {row.get('assureur','N/A')} "
                    f"· sim={s:.3f}"):
                st.markdown(f"""
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
                    <div><strong style="color:#64748b;font-size:0.75rem;">FRENCH
                        </strong><br>{str(row.get('avis',''))[:400]}</div>
                    <div><strong style="color:#64748b;font-size:0.75rem;">ENGLISH
                        </strong><br>{str(row.get('avis_en',''))[:400]}</div>
                </div>
                <div style="margin-top:8px;">{badges}
                    <span class="badge badge-slate">{sent}</span></div>
                """, unsafe_allow_html=True)
