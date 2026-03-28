"""
helpers.py — Shared utilities: text cleaning, model-based category detection,
CamemBERT prediction, sentiment derivation, retrieval.
"""

import re
import numpy as np
import pandas as pd

from config import STOPWORDS

# ═══════════════════════════════════════════════════════════════════════
# MODULE-LEVEL MODEL REFS  (set once by app.py via init_models)
# ═══════════════════════════════════════════════════════════════════════

_models = {}


def init_models(*, tfidf=None, lr_cat=None):
    """Called once from app.py after loading artifacts."""
    if tfidf is not None:
        _models['tfidf'] = tfidf
    if lr_cat is not None:
        _models['lr_cat'] = lr_cat


# ═══════════════════════════════════════════════════════════════════════
# TEXT PROCESSING
# ═══════════════════════════════════════════════════════════════════════

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ''
    text = text.lower()
    text = re.sub(r'http\S+|www\.\S+', ' ', text)
    text = re.sub(r'\S+@\S+', ' ', text)
    text = re.sub(r'\b\d+\b', ' ', text)
    text = re.sub(r'[^\w\s\u00C0-\u024F]', ' ', text)
    text = re.sub(r'_', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def clean_for_tfidf(text: str) -> str:
    return ' '.join(
        t for t in clean_text(text).split()
        if t not in STOPWORDS and len(t) > 2
    )


def predict_proba_pipeline(texts, tfidf, lr_star):
    """LIME-compatible wrapper: raw texts → class probabilities."""
    vecs = tfidf.transform([clean_for_tfidf(t) for t in texts])
    return lr_star.predict_proba(vecs)


# ═══════════════════════════════════════════════════════════════════════
# CATEGORY DETECTION  (model-based, trained on zero-shot BART-MNLI labels)
# ═══════════════════════════════════════════════════════════════════════

def detect_categories(text: str) -> list:
    """Predict review category using the supervised TF-IDF + LR classifier
    trained on BART-MNLI zero-shot labels (notebook cell 129).
    Returns [(category, probability), ...] sorted by descending probability.
    """
    tfidf = _models.get('tfidf')
    lr_cat = _models.get('lr_cat')

    if tfidf is None or lr_cat is None:
        return [('General', 1.0)]

    cleaned = clean_for_tfidf(text)
    if not cleaned.strip():
        return [('General', 1.0)]

    vec = tfidf.transform([cleaned])
    proba = lr_cat.predict_proba(vec)[0]
    classes = lr_cat.classes_

    # Return all classes with P > 5%, sorted descending
    pairs = sorted(zip(classes, proba), key=lambda x: -x[1])
    result = [(c, float(p)) for c, p in pairs if p > 0.05]
    return result[:5] if result else [('General', 1.0)]


def detect_main_category(text: str) -> str:
    """Return just the top predicted category label."""
    cats = detect_categories(text)
    return cats[0][0]


# ═══════════════════════════════════════════════════════════════════════
# CAMEMBERT PREDICTION
# ═══════════════════════════════════════════════════════════════════════

def predict_with_camembert(text: str, model, tokenizer, device='cpu'):
    """Predict star rating (1-5) with fine-tuned CamemBERT.
    Returns (predicted_star, probabilities_array).
    """
    import torch

    inputs = tokenizer(
        text, return_tensors='pt', truncation=True,
        padding='max_length', max_length=128
    )
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        logits = model(**inputs).logits

    proba = torch.softmax(logits, dim=-1).cpu().numpy()[0]  # shape (5,)
    pred_class = int(proba.argmax()) + 1  # 0-4 → 1-5
    return pred_class, proba


def predict_sentiment_camembert(text: str, model, tokenizer, device='cpu'):
    """Predict sentiment (3 classes) with fine-tuned CamemBERT.
    Returns (predicted_label, probabilities_array, class_labels).
    Classes are determined from the model's config (id2label).
    """
    import torch

    inputs = tokenizer(
        text, return_tensors='pt', truncation=True,
        padding='max_length', max_length=128
    )
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        logits = model(**inputs).logits

    proba = torch.softmax(logits, dim=-1).cpu().numpy()[0]

    # Mapping: 0 → negative, 1 → neutral, 2 → positive
    labels = ['negative', 'neutral', 'positive']

    pred_idx = int(proba.argmax())
    pred_label = labels[pred_idx]
    return pred_label, proba, labels


# ═══════════════════════════════════════════════════════════════════════
# UI HELPERS
# ═══════════════════════════════════════════════════════════════════════

def conf_bar(label: str, pct: float, color: str) -> str:
    return (
        f'<div class="conf-row"><span class="conf-label">{label}</span>'
        f'<div class="conf-track"><div class="conf-fill" '
        f'style="width:{pct*100:.0f}%;background:{color};"></div></div>'
        f'<span class="conf-pct">{pct:.0%}</span></div>'
    )


# ═══════════════════════════════════════════════════════════════════════
# SEMANTIC RETRIEVAL
# ═══════════════════════════════════════════════════════════════════════

def semantic_retrieve(query_text: str, df, top_k: int = 5,
                      insurer_filter=None):
    """Retrieve top-k reviews by cosine similarity on sentence embeddings."""
    from loaders import load_embeddings, load_sentence_model

    embs = load_embeddings()
    model = load_sentence_model()
    qv = model.encode([query_text], normalize_embeddings=True)
    scores = (embs @ qv.T).flatten()

    mask = np.ones(len(df), dtype=bool)
    if insurer_filter:
        mask &= df['assureur'].isin(insurer_filter).values
    sc = scores.copy()
    sc[~mask] = -1
    top_indices = sc.argsort()[-top_k:][::-1]
    return top_indices, scores


# ═══════════════════════════════════════════════════════════════════════
# DISPLAY HELPERS
# ═══════════════════════════════════════════════════════════════════════

def star_display(note, html=True):
    """Render star rating as clean text, no emojis."""
    if pd.isna(note):
        return "—"
    n = int(note)
    if html:
        filled = '<span style="color:var(--secondary);">★</span>' * n
        empty = '<span style="color:var(--surface-container);">★</span>' * (5 - n)
        return f'{filled}{empty}'
    return f'{n}/5'
