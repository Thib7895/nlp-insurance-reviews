"""
pages/explainability.py — LIME perturbation analysis + TF-IDF coefficient decomposition.
"""

import re
import streamlit as st
import pandas as pd

from helpers import clean_for_tfidf, predict_proba_pipeline
from loaders import load_lime


def render(df, tfidf, lr_star, **_):
    st.markdown("## Model explainability")
    st.caption("Understand prediction drivers with LIME perturbation analysis "
               "and TF-IDF coefficient decomposition.")
    st.info(
        "Explanations use the **LR + TF-IDF** model (50.8% accuracy) rather than "
        "CamemBERT (53.8%) because LIME requires hundreds of perturbation predictions "
        "per explanation. The LR model runs in milliseconds, making real-time "
        "explanations possible. Predictions may occasionally differ from the "
        "CamemBERT model used in the Prediction tab."
    )

    user_review = st.text_area(
        "", height=120,
        placeholder="Ex: Très bon rapport qualité prix, service rapide et efficace !")
    method = st.radio("Method", ["LIME", "TF-IDF coefficients", "Both"],
                      horizontal=True)

    if st.button("Explain") and user_review.strip():
        cleaned = clean_for_tfidf(user_review)
        vec = tfidf.transform([cleaned])
        pred = lr_star.predict(vec)[0]
        proba = lr_star.predict_proba(vec)[0]

        st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi-card"><div class="kpi-value">{int(pred)}★</div>
                <div class="kpi-label">Predicted ({int(pred)}/5)</div></div>
            <div class="kpi-card"><div class="kpi-value">{proba[int(pred)-1]:.0%}</div>
                <div class="kpi-label">Confidence</div></div>
        </div>""", unsafe_allow_html=True)

        # ── LIME ──
        if method in ["LIME", "Both"]:
            _show_lime(user_review, pred, tfidf, lr_star)

        # ── TF-IDF ──
        if method in ["TF-IDF coefficients", "Both"]:
            _show_tfidf(vec, pred, tfidf, lr_star)


def _show_lime(user_review, pred, tfidf, lr_star):
    st.markdown('<div class="section-title">LIME — Local perturbation analysis</div>',
                unsafe_allow_html=True)
    st.caption("LIME creates ~2000 random variations of your text and measures "
               "which words most affect the prediction.")

    # Build a closure so LIME gets the right models
    def _lime_predict(texts):
        return predict_proba_pipeline(texts, tfidf, lr_star)

    with st.spinner("Running LIME analysis..."):
        explainer = load_lime()
        exp = explainer.explain_instance(
            user_review, _lime_predict,
            num_features=15, num_samples=2000, labels=[int(pred) - 1])
        lime_weights = exp.as_list(label=int(pred) - 1)

    if lime_weights:
        max_w = max(abs(w) for _, w in lime_weights) or 1
        for word, weight in lime_weights:
            pct = abs(weight) / max_w * 100
            cls = 'pos' if weight > 0 else 'neg'
            sign = '+' if weight > 0 else ''
            st.markdown(f"""
            <div class="lime-row">
                <span class="lime-word">{word}</span>
                <div class="lime-bar {cls}"
                     style="width:{pct:.0f}%;max-width:250px;"></div>
                <span class="lime-score {cls}">{sign}{weight:.4f}</span>
            </div>""", unsafe_allow_html=True)

        # Highlighted text
        st.markdown('<div class="section-title">Highlighted input</div>',
                    unsafe_allow_html=True)
        hl = user_review
        weights_dict = dict(lime_weights)
        # Sort by length descending so longer words get replaced first
        for w in sorted(weights_dict.keys(), key=len, reverse=True):
            wt = weights_dict[w]
            c = 'hl-pos' if wt > 0 else 'hl-neg'
            # Use word boundaries (\b) to avoid matching inside HTML tags
            # Only replace in the original text, not inside already-inserted spans
            pattern = r'\b' + re.escape(w) + r'\b'
            hl = re.sub(pattern, f'<span class="{c}">{w}</span>',
                        hl, count=1, flags=re.IGNORECASE)
        st.markdown(
            f'<div style="line-height:2;font-size:1.05rem;">{hl}</div>',
            unsafe_allow_html=True)
        st.caption("🟢 Supports predicted class · 🔴 Opposes predicted class")


def _show_tfidf(vec, pred, tfidf, lr_star):
    st.markdown(
        '<div class="section-title">TF-IDF coefficient decomposition</div>',
        unsafe_allow_html=True)
    feat = tfidf.get_feature_names_out()
    nz = vec.nonzero()[1]
    if len(nz) > 0:
        cidx = list(lr_star.classes_).index(pred)
        coefs = lr_star.coef_[cidx]
        ws = [{'Word': feat[i], 'TF-IDF': vec[0, i],
               'Coef': coefs[i], 'Contrib': vec[0, i] * coefs[i]}
              for i in nz]
        wdf = pd.DataFrame(ws).sort_values('Contrib', key=abs, ascending=False)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Supporting →**")
            for _, r in wdf[wdf['Contrib'] > 0].head(10).iterrows():
                st.markdown(
                    f"`{r['Word']}` → <span style='color:#059669;"
                    f"font-weight:600'>+{r['Contrib']:.4f}</span>",
                    unsafe_allow_html=True)
        with c2:
            st.markdown("**Opposing →**")
            for _, r in wdf[wdf['Contrib'] < 0].head(10).iterrows():
                st.markdown(
                    f"`{r['Word']}` → <span style='color:#dc2626;"
                    f"font-weight:600'>{r['Contrib']:.4f}</span>",
                    unsafe_allow_html=True)
        with st.expander("Full contribution table"):
            st.dataframe(
                wdf.style.format(
                    {'TF-IDF': '{:.4f}', 'Coef': '{:.4f}', 'Contrib': '{:.4f}'})
                .background_gradient(subset=['Contrib'], cmap='RdYlGn'),
                use_container_width=True, hide_index=True)
