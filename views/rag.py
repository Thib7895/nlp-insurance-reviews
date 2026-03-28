"""
pages/rag.py — Retrieval-Augmented Generation with structured prompting
and source citation tracking.
"""

import streamlit as st
import pandas as pd

from helpers import detect_categories, semantic_retrieve
from loaders import generate_answer


def render(df, **_):
    st.markdown("## Retrieval-Augmented Generation")
    st.caption(
        "Ask a question about insurance reviews — the system retrieves relevant "
        "reviews via semantic search, then synthesizes an answer with source "
        "citations using gpt-oss-120b.")

    question = st.text_input(
        "", placeholder="Ex: What do customers think about AXA's claim processing?")
    c1, c2, c3 = st.columns(3)
    with c1:
        n_ctx = st.slider("Context reviews", 3, 15, 7)
    with c2:
        max_len = st.slider("Max answer length", 300, 2048, 1024)
    with c3:
        f_ins = st.multiselect(
            "Filter insurer (optional)",
            sorted(df['assureur'].dropna().unique()), key="rag_ins")

    if st.button("Generate answer") and question.strip():
        # ── Step 1: Retrieval ──
        with st.spinner("Retrieving relevant reviews..."):
            top_indices, scores = semantic_retrieve(
                question, df, top_k=n_ctx,
                insurer_filter=f_ins if f_ins else None)

        # Build structured context
        ctx_entries = []
        for i, idx in enumerate(top_indices, 1):
            r = df.iloc[idx]
            stars_str = (f"{int(r['note'])}/5"
                         if pd.notna(r.get('note')) else "N/A")
            insurer = r.get('assureur', 'Unknown')
            sentiment = r.get('sentiment', 'unknown')
            review_en = str(r.get('avis_en', ''))[:250]
            cats = detect_categories(
                str(r.get('avis', '')) + ' ' + str(r.get('avis_en', '')))
            topic = cats[0][0] if cats else 'General'
            ctx_entries.append(
                f"[Source {i}] Insurer: {insurer} | Rating: {stars_str} | "
                f"Sentiment: {sentiment} | Topic: {topic}\n"
                f"Review: {review_en}")

        # ── Step 2: Generation ──
        system_prompt = (
            "You are an expert insurance review analyst. Your task is to synthesize "
            "customer reviews into a clear, structured answer.\n\n"
            "RULES:\n"
            "- Always cite sources using [Source N] notation\n"
            "- Mention specific insurers by name when relevant\n"
            "- Note sentiment trends (how many positive vs negative)\n"
            "- Identify key themes (pricing, claims, service, etc.)\n"
            "- Be balanced: report both positives and negatives\n"
            "- End with a confidence note based on source agreement\n"
            "- Write in clear, professional English"
        )

        user_prompt = (
            f"QUESTION: {question}\n\n"
            f"RETRIEVED REVIEWS ({len(ctx_entries)} sources):\n\n"
            + "\n\n".join(ctx_entries)
            + "\n\nProvide a comprehensive answer citing [Source N] for each claim."
        )

        with st.spinner("Generating synthesized answer..."):
            answer = generate_answer(user_prompt, max_tokens=max_len,
                                     system_prompt=system_prompt)

        # ── Display answer ──
        st.markdown('<div class="section-title">Generated answer</div>',
                    unsafe_allow_html=True)
        st.markdown(f'<div class="summary-block">{answer}</div>',
                    unsafe_allow_html=True)

        # ── Source attribution ──
        st.markdown('<div class="section-title">Retrieved sources</div>',
                    unsafe_allow_html=True)

        cited = set()
        for i in range(1, len(top_indices) + 1):
            if f"Source {i}" in answer or f"source {i}" in answer.lower():
                cited.add(i)

        for i, idx in enumerate(top_indices, 1):
            r = df.iloc[idx]
            stars = (f"{int(r['note'])}★"
                     if pd.notna(r.get('note')) else "—")
            insurer = r.get('assureur', 'N/A')
            sentiment = r.get('sentiment', '')
            sim = scores[idx]
            cls = "rag-source-used" if i in cited else "rag-source-unused"
            tag = (" · <strong style='color:#006a61;'>✓ CITED</strong>"
                   if i in cited else "")

            st.markdown(f"""
            <div class="source-card {cls}">
                <div style="display:flex;justify-content:space-between;
                     align-items:center;margin-bottom:6px;">
                    <strong>[Source {i}]</strong> {stars} · <em>{insurer}</em>
                        · {sentiment}{tag}
                    <span style="font-family:'JetBrains Mono';font-size:0.78rem;
                          color:#64748b;">sim={sim:.3f}</span>
                </div>
                <div style="font-size:0.85rem;color:#475569;">
                    {str(r.get('avis_en',''))[:250]}...</div>
            </div>""", unsafe_allow_html=True)

        # ── Pipeline explanation ──
        with st.expander("RAG pipeline details"):
            st.markdown(f"""
            **Retrieval:** Sentence-transformer (MiniLM-L6-v2) encodes the query
            and computes cosine similarity against {len(df):,} pre-computed
            review embeddings. Top-{n_ctx} reviews retrieved.

            **Augmentation:** Retrieved reviews are formatted as numbered sources
            with metadata (insurer, rating, sentiment, topic).

            **Generation:** gpt-oss-120b (via Groq) 
            generates a synthesized answer with explicit [Source N] citations.
            """)
