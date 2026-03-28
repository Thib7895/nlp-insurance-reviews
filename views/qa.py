"""
pages/qa.py — Dual-mode Question Answering:
  • Extractive QA with CamemBERT fine-tuned on FQuAD/PIAF
  • Analytical QA on structured data
"""

import re
import streamlit as st
import pandas as pd
import numpy as np

from helpers import semantic_retrieve
from loaders import load_qa_model


def render(df, results=None, **_):
    st.markdown("## Question Answering")
    st.caption(
        "Two QA modes: **Extractive QA** extracts exact answers from reviews "
        "using CamemBERT-SQuAD. **Analytical QA** computes answers from "
        "structured data.")

    qa_mode = st.radio("Mode", ["Extractive QA", "Analytical QA"],
                       horizontal=True)

    if qa_mode == "Extractive QA":
        _extractive_qa(df)
    else:
        _analytical_qa(df, results)


# ═══════════════════════════════════════════════════════════════════════
# EXTRACTIVE QA
# ═══════════════════════════════════════════════════════════════════════

def _extractive_qa(df):
    st.markdown(
        '<div class="section-title">Extractive QA — CamemBERT-SQuAD</div>',
        unsafe_allow_html=True)
    st.caption(
        "Ask a question in French or English. The system retrieves relevant "
        "reviews, then a fine-tuned CamemBERT extracts the exact answer span.")

    question = st.text_input(
        "Your question",
        placeholder="Ex: Quel est le problème principal avec le service client ?",
        key="qa_ext_q")
    c1, c2 = st.columns(2)
    with c1:
        n_ctx = st.slider("Context reviews", 3, 10, 5, key="qa_n")
    with c2:
        f_ins = st.multiselect(
            "Filter insurer",
            sorted(df['assureur'].dropna().unique()), key="qa_ins")

    if st.button("Extract answer", key="qa_ext_btn") and question.strip():

        # Step 1: Retrieve
        with st.spinner("Retrieving context..."):
            top_indices, scores = semantic_retrieve(
                question, df, top_k=n_ctx,
                insurer_filter=f_ins if f_ins else None)

        # Step 2: Build context
        context_parts = []
        for idx in top_indices:
            r = df.iloc[idx]
            review_fr = str(r.get('avis', ''))
            if len(review_fr.strip()) > 10:
                context_parts.append(review_fr[:500])
        full_context = " ".join(context_parts)

        if not full_context.strip():
            st.warning("No relevant reviews found for this query.")
            return

        # Step 3: Run extractive QA
        with st.spinner("Running CamemBERT extractive QA..."):
            try:
                qa_pipeline = load_qa_model()

                # Chunk context for 512-token limit
                max_ctx = 1500
                chunks = []
                for i in range(0, len(full_context), max_ctx - 200):
                    chunk = full_context[i:i + max_ctx]
                    if len(chunk.strip()) > 50:
                        chunks.append(chunk)

                all_answers = []
                for chunk in chunks[:5]:
                    try:
                        result = qa_pipeline(question=question, context=chunk)
                        all_answers.append(result)
                    except Exception:
                        pass

                if all_answers:
                    all_answers.sort(key=lambda x: x['score'], reverse=True)
                    best = all_answers[0]
                    _display_extractive_result(
                        best, all_answers, top_indices, scores, df, question)
                else:
                    st.warning(
                        "The QA model could not extract an answer. "
                        "Try rephrasing your question or selecting "
                        "different insurers.")

            except Exception as e:
                st.error(f"QA model error: {e}")
                st.info("Falling back to semantic search results...")
                for i, idx in enumerate(top_indices, 1):
                    r = df.iloc[idx]
                    stars = (f"{int(r['note'])}★"
                             if pd.notna(r.get('note')) else "")
                    st.markdown(
                        f'<div class="source-card"><strong>{i}.</strong> '
                        f'{stars} <em>{r.get("assureur","")}</em> — '
                        f'{str(r.get("avis",""))[:250]}</div>',
                        unsafe_allow_html=True)

    with st.expander("Extractive QA pipeline details"):
        st.markdown("""
        **Model:** `etalab-ia/camembert-base-squadFR-fquad-piaf` — CamemBERT
        fine-tuned on French QA datasets (FQuAD + PIAF).

        **Pipeline:**
        1. **Semantic retrieval** — query encoded with MiniLM-L6-v2, top-k
           reviews retrieved by cosine similarity
        2. **Context assembly** — French reviews concatenated into chunks
           (≤512 tokens each)
        3. **Span extraction** — CamemBERT reads each chunk and identifies
           the most relevant answer span
        4. **Ranking** — answers ranked by confidence across all chunks
        5. **Highlighting** — best answer highlighted in source context
        """)


def _display_extractive_result(best, all_answers, top_indices, scores,
                                df, question):
    """Display the best extractive answer with context highlighting."""
    conf_color = ('#006a61' if best['score'] > 0.5
                  else '#c8694b' if best['score'] > 0.2 else '#ba1a1a')
    conf_label = ('High' if best['score'] > 0.5
                  else 'Medium' if best['score'] > 0.2 else 'Low')

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card" style="grid-column: span 2;">
            <div class="kpi-label">Extracted answer</div>
            <div class="kpi-value" style="font-size:1.1rem;color:#0f172a;">
                "{best['answer']}"</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-value" style="color:{conf_color}">
                {best['score']:.0%}</div>
            <div class="kpi-label">Confidence ({conf_label})</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Context with highlighted answer
    st.markdown('<div class="section-title">Answer in context</div>',
                unsafe_allow_html=True)
    for i, idx in enumerate(top_indices, 1):
        r = df.iloc[idx]
        review_text = str(r.get('avis', ''))[:400]
        stars = (f"{int(r['note'])}★"
                 if pd.notna(r.get('note')) else "")
        insurer = r.get('assureur', 'N/A')

        highlighted = review_text
        answer_text = best['answer']
        if answer_text.lower() in review_text.lower():
            pattern = re.compile(re.escape(answer_text), re.IGNORECASE)
            highlighted = pattern.sub(
                f'<span class="qa-highlight">{answer_text}</span>',
                highlighted, count=1)

        st.markdown(f"""
        <div class="qa-context">
            <strong>[{i}]</strong> {stars} <em>{insurer}</em>
            (sim={scores[idx]:.3f})<br>
            {highlighted}
        </div>""", unsafe_allow_html=True)

    # Alternative answers
    if len(all_answers) > 1:
        with st.expander(
                f"Alternative answers ({len(all_answers)-1} more)"):
            for alt in all_answers[1:5]:
                st.markdown(
                    f"• **\"{alt['answer']}\"** — "
                    f"confidence: {alt['score']:.1%}")


# ═══════════════════════════════════════════════════════════════════════
# ANALYTICAL QA
# ═══════════════════════════════════════════════════════════════════════

def _analytical_qa(df, results):
    st.markdown(
        '<div class="section-title">Analytical QA — Structured data queries'
        '</div>',
        unsafe_allow_html=True)
    st.caption("Pre-built analytical queries computed directly from "
               "structured data columns.")

    qc1, qc2, qc3, qc4 = st.columns(4)
    quick = None
    if qc1.button("Best insurer"):
        quick = "best rated insurer"
    if qc2.button("Worst insurer"):
        quick = "worst rated insurer"
    if qc3.button("Overall stats"):
        quick = "how many reviews"
    if qc4.button("Model comparison"):
        quick = "model performance"

    question = st.text_input("Or type your question:", value="",
                             key="qa_analytical_q")
    q = (quick or question).lower() if (quick or question) else ""

    if q and (st.button("Answer", key="qa_analytical_btn") or quick):
        import plotly.graph_objects as go
        answered = False

        if any(w in q for w in ['best', 'highest', 'top', 'meilleur']):
            ranked = (df.dropna(subset=['note']).groupby('assureur')
                      .agg(avg=('note', 'mean'), count=('note', 'count'))
                      .query('count>=20').sort_values('avg', ascending=False))
            st.markdown(
                '<div class="section-title">Top rated insurers (min 20 reviews)'
                '</div>', unsafe_allow_html=True)
            t10 = ranked.head(10)
            fig = go.Figure(go.Bar(
                x=t10['avg'], y=t10.index, orientation='h',
                marker_color=['#006a61' if v >= 4 else '#c8694b' if v >= 3
                              else '#ba1a1a' for v in t10['avg']],
                text=[f"{v:.2f}" for v in t10['avg']],
                textposition='outside'))
            fig.update_layout(
                height=350, margin=dict(l=20, r=60, t=10, b=20),
                xaxis=dict(range=[0, 5.5]),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
            st.info(f"**{ranked.index[0]}** leads with "
                    f"{ranked.iloc[0]['avg']:.2f} across "
                    f"{int(ranked.iloc[0]['count'])} reviews.")
            answered = True

        elif any(w in q for w in ['worst', 'lowest', 'pire']):
            ranked = (df.dropna(subset=['note']).groupby('assureur')
                      .agg(avg=('note', 'mean'), count=('note', 'count'))
                      .query('count>=20').sort_values('avg', ascending=True))
            t10 = ranked.head(10)
            fig = go.Figure(go.Bar(
                x=t10['avg'], y=t10.index, orientation='h',
                marker_color=['#ba1a1a' if v < 3 else '#c8694b' if v < 4
                              else '#006a61' for v in t10['avg']],
                text=[f"{v:.2f}" for v in t10['avg']],
                textposition='outside'))
            fig.update_layout(
                height=350, margin=dict(l=20, r=60, t=10, b=20),
                xaxis=dict(range=[0, 5.5]),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
            answered = True

        elif any(w in q for w in ['how many', 'combien', 'count',
                                  'nombre', 'overall', 'reviews']):
            st.markdown(f"""
            <div class="kpi-grid">
                <div class="kpi-card"><div class="kpi-value">{len(df):,}</div>
                    <div class="kpi-label">Total reviews</div></div>
                <div class="kpi-card"><div class="kpi-value">
                    {df['assureur'].nunique()}</div>
                    <div class="kpi-label">Insurers</div></div>
                <div class="kpi-card"><div class="kpi-value">
                    {df['note'].notna().sum():,}</div>
                    <div class="kpi-label">With ratings</div></div>
                <div class="kpi-card"><div class="kpi-value">
                    {df['note'].dropna().mean():.2f}</div>
                    <div class="kpi-label">Avg rating</div></div>
            </div>""", unsafe_allow_html=True)
            st.bar_chart(df['assureur'].value_counts().head(15))
            answered = True

        elif any(w in q for w in ['model', 'performance', 'accuracy',
                                  'f1', 'comparison']):
            if results:
                for task, models in results.items():
                    st.markdown(
                        f'<div class="section-title">Results: {task}</div>',
                        unsafe_allow_html=True)
                    rdf = pd.DataFrame(models).T.sort_values(
                        'macro_f1', ascending=False)
                    st.dataframe(
                        rdf.style.format('{:.3f}')
                        .background_gradient(subset=['macro_f1'], cmap='Greens'),
                        use_container_width=True)
            answered = True

        if not answered:
            st.info("No structured query matched — running semantic search...")
            top, sim_scores = semantic_retrieve(q, df, top_k=5)
            for i, idx in enumerate(top, 1):
                r = df.iloc[idx]
                stars = (f"{int(r['note'])}★"
                         if pd.notna(r.get('note')) else "")
                st.markdown(
                    f'<div class="review-card">'
                    f'<div class="review-meta">{i}. {stars} · '
                    f'{r.get("assureur","")}</div>'
                    f'<div class="review-text">'
                    f'{str(r.get("avis",""))[:300]}</div></div>',
                    unsafe_allow_html=True)
