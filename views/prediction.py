"""
pages/prediction.py — Three separate trained models:
  • Star rating:  CamemBERT fine-tuned
  • Sentiment:    CamemBERT fine-tuned (camembert_sent)
  • Categories:   TF-IDF + lr_cat  (trained on BART-MNLI zero-shot labels)
"""

import streamlit as st
import numpy as np

from helpers import (clean_for_tfidf, detect_categories, conf_bar,
                     predict_with_camembert, predict_sentiment_camembert)


def render(df, tfidf, lr_star, lr_cat,
           cam_model, cam_tokenizer, cam_device,
           cam_sent_model, cam_sent_tokenizer, cam_sent_device, **_):
    st.markdown("## Predict review sentiment & rating")
    st.caption("Enter a French or English insurance review — three separate "
               "trained models predict star rating, sentiment, and category.")

    # Show active models / errors
    missing = []
    if cam_model is None:
        missing.append("⚠️ **CamemBERT (stars)** — model not loaded.")
    if cam_sent_model is None:
        missing.append("⚠️ **CamemBERT (sentiment)** — model not loaded.")

    if missing:
        st.error("Some models failed to load. Affected predictions will be "
                 "unavailable:\n\n" + "\n".join(missing))
    else:
        st.info("**Stars:** CamemBERT (53.8% acc) · "
                "**Sentiment:** CamemBERT (90.0% acc) · "
                "**Categories:** TF-IDF + LR (trained on BART-MNLI labels)")

    user_review = st.text_area(
        "", height=120,
        placeholder="Ex: Le service client est déplorable, j'attends depuis "
                    "3 mois pour un remboursement...")

    if st.button("Analyze review") and user_review.strip():

        # ── 1. STAR RATING (CamemBERT only) ──
        if cam_model is not None:
            star_pred, star_proba = predict_with_camembert(
                user_review, cam_model, cam_tokenizer, cam_device)
        else:
            star_pred, star_proba = None, None

        # ── 2. SENTIMENT (CamemBERT only) ──
        if cam_sent_model is not None:
            sent_pred, sent_proba, sent_labels = predict_sentiment_camembert(
                user_review, cam_sent_model, cam_sent_tokenizer, cam_sent_device)
        else:
            sent_pred, sent_proba, sent_labels = None, None, None

        # ── 3. CATEGORIES (trained classifier: lr_cat) ──
        categories = detect_categories(user_review)
        main_cat = categories[0][0] if categories else 'General'

        # ── DISPLAY: KPI CARDS ──
        sent_colors = {'positive': '#006a61', 'negative': '#ba1a1a',
                       'neutral': '#c8694b'}

        star_value = f"{star_pred}★" if star_pred else "—"
        star_label = f"Stars ({star_pred}/5)" if star_pred else "Stars (unavailable)"
        sent_value = sent_pred.upper() if sent_pred else "—"
        sent_color = sent_colors.get(sent_pred, '#475569') if sent_pred else '#475569'
        sent_label = "Sentiment" if sent_pred else "Sentiment (unavailable)"
        conf_value = (f"{star_proba[star_pred-1]:.0%}"
                      if star_pred and star_proba is not None else "—")

        st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-value">{star_value}</div>
                <div class="kpi-label">{star_label}
                </div></div>
            <div class="kpi-card">
                <div class="kpi-value"
                    style="color:{sent_color}">
                    {sent_value}</div>
                <div class="kpi-label">{sent_label}</div></div>
            <div class="kpi-card">
                <div class="kpi-value" style="font-size:1.1rem;">{main_cat}
                </div>
                <div class="kpi-label">Category</div></div>
            <div class="kpi-card">
                <div class="kpi-value" style="font-size:1.2rem;">
                    {conf_value}</div>
                <div class="kpi-label">Star confidence</div></div>
        </div>
        """, unsafe_allow_html=True)

        # ── CONFIDENCE BREAKDOWN ──
        st.markdown('<div class="section-title">Confidence breakdown</div>',
                    unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown("**Star probabilities**")
            if star_proba is not None:
                star_colors_list = ['#ba1a1a', '#c8694b', '#43474e',
                                    '#006a61', '#131b2e']
                for i in range(5):
                    st.markdown(
                        conf_bar(f"{i+1}★", float(star_proba[i]),
                                 star_colors_list[i]),
                        unsafe_allow_html=True)
            else:
                st.caption("Model not available.")

        with c2:
            st.markdown("**Sentiment probabilities**")
            if sent_proba is not None and sent_labels is not None:
                for cls, prob in zip(sent_labels, sent_proba):
                    st.markdown(
                        conf_bar(cls.capitalize(), float(prob),
                                 sent_colors.get(cls, '#64748b')),
                        unsafe_allow_html=True)
            else:
                st.caption("Model not available.")

        with c3:
            st.markdown("**Categories detected**")
            badge_cls = ['badge-indigo', 'badge-emerald', 'badge-amber',
                         'badge-rose', 'badge-sky', 'badge-slate']
            for i, (cat, score) in enumerate(categories[:5]):
                bc = badge_cls[i % len(badge_cls)]
                short = cat.split(' and ')[0] if ' and ' in cat else cat
                st.markdown(
                    f'<span class="badge {bc}">{short} · {score:.0%}</span>',
                    unsafe_allow_html=True)

        # ── PIPELINE DETAILS ──
        with st.expander("Prediction pipeline details"):
            st.markdown(f"""
            **Star rating:** {"CamemBERT" if cam_model else "❌ Not available"}
            {"- CamemBERT-base fine-tuned 10 epochs on 19k French reviews with label smoothing (53.8% acc, 0.498 F1)" if cam_model else "- Model failed to load."}

            **Sentiment analysis:** {"CamemBERT" if cam_sent_model else "❌ Not available"}
            {"- CamemBERT fine-tuned for 3-class sentiment (90.0% acc, 0.729 F1)" if cam_sent_model else "- Model failed to load."}

            **Category detection:** TF-IDF + Logistic Regression
            - Training labels generated by zero-shot BART-MNLI on 24k reviews
            - High-confidence samples (score > 0.50) used as training data
            - {f"{len(lr_cat.classes_)} classes: {', '.join(lr_cat.classes_)}" if lr_cat else "8 classes: Cancellation and termination, Claims processing, Communication and transparency, Coverage and benefits, Customer service and support, Enrollment and subscription, Pricing and cost, Reimbursement and refund"}
            """)

