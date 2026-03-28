"""
loaders.py — Cached loaders for models, data, and embeddings.
"""

import streamlit as st
import pandas as pd
import numpy as np
import pickle
import re
import os

from huggingface_hub import hf_hub_download, snapshot_download

from config import ARTIFACTS_DIR

HF_MODEL_REPO = "thibz7892/NLP_camembert_star_prediction"
HF_DATASET_REPO = "thibz7892/Dataset_Projet_NLP_2"


# ═══════════════════════════════════════════════════════════════════════
# DATA
# ═══════════════════════════════════════════════════════════════════════

@st.cache_resource(show_spinner="⏳ Chargement des modèles depuis HuggingFace...")
def load_artifacts():
    """Load TF-IDF vectorizer, LR models (star, category), and results."""
    tfidf_path = hf_hub_download(repo_id=HF_MODEL_REPO, filename="tfidf.pkl")
    with open(tfidf_path, 'rb') as f: tfidf = pickle.load(f)

    lr_star_path = hf_hub_download(repo_id=HF_MODEL_REPO, filename="lr_star.pkl")
    with open(lr_star_path, 'rb') as f: lr_star = pickle.load(f)

    results_path = hf_hub_download(repo_id=HF_MODEL_REPO, filename="results.pkl")
    with open(results_path, 'rb') as f: results = pickle.load(f)

    # Category classifier (trained on zero-shot BART-MNLI labels)
    try:
        cat_path = hf_hub_download(repo_id=HF_MODEL_REPO, filename="lr_cat.pkl")
        with open(cat_path, 'rb') as f: lr_cat = pickle.load(f)
    except Exception:
        lr_cat = None

    return tfidf, lr_star, lr_cat, results


@st.cache_data(show_spinner="⏳ Téléchargement du dataset depuis HuggingFace...")
def load_data():
    """Load enriched dataframe and clean repeated-char artefacts."""
    df_path = hf_hub_download(repo_id=HF_DATASET_REPO, filename="df_enriched.csv", repo_type="dataset")
    df = pd.read_csv(df_path, low_memory=False)
    for col in ['avis', 'avis_en', 'avis_clean', 'avis_tokens']:
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: re.sub(r'(.)\1{4,}', r'\1\1\1', x).strip()
                if isinstance(x, str) else x
            )

    # Ensure 'sentiment' column exists
    # Priority: sentiment_nlp (NLP-based) > sentiment (may be star-derived)
    if 'sentiment_nlp' in df.columns:
        df['sentiment'] = df['sentiment_nlp']
    elif 'sentiment' not in df.columns:
        # No sentiment at all — create empty column to avoid KeyErrors
        df['sentiment'] = pd.NA

    return df


@st.cache_resource(show_spinner="⏳ Téléchargement des embeddings...")
def load_embeddings():
    emb_path = hf_hub_download(repo_id=HF_DATASET_REPO, filename="review_embeddings.npy", repo_type="dataset")
    return np.load(emb_path)


# ═══════════════════════════════════════════════════════════════════════
# MODELS
# ═══════════════════════════════════════════════════════════════════════

@st.cache_resource
def load_sentence_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer('all-MiniLM-L6-v2')


@st.cache_resource(show_spinner="⏳ Chargement de CamemBERT (stars) depuis HuggingFace...")
def load_camembert():
    """Load fine-tuned CamemBERT for star rating prediction (5 classes).
    Returns (model, tokenizer, device) or (None, None, 'cpu') if not available."""
    import torch

    try:
        from transformers import (CamembertForSequenceClassification,
                                  CamembertTokenizer)
        
        local_dir = snapshot_download(
            repo_id=HF_MODEL_REPO,
            allow_patterns=["camembert_star/*"]
        )
        cam_path = os.path.join(local_dir, "camembert_star")

        model = CamembertForSequenceClassification.from_pretrained(cam_path)
        tokenizer = CamembertTokenizer.from_pretrained(cam_path)
        model.eval()
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        model.to(device)
        return model, tokenizer, device
    except Exception as e:
        st.warning(f"CamemBERT (stars) load error: {e}")

    return None, None, 'cpu'


@st.cache_resource(show_spinner="⏳ Chargement de CamemBERT (sentiment) depuis HuggingFace...")
def load_camembert_sent():
    """Load fine-tuned CamemBERT for sentiment prediction (3 classes).
    Returns (model, tokenizer, device) or (None, None, 'cpu') if not available."""
    import torch

    try:
        from transformers import (CamembertForSequenceClassification,
                                  CamembertTokenizer)
        
        local_dir = snapshot_download(
            repo_id=HF_MODEL_REPO,
            allow_patterns=["camembert_sent/*"]
        )
        cam_path = os.path.join(local_dir, "camembert_sent")

        model = CamembertForSequenceClassification.from_pretrained(cam_path)
        tokenizer = CamembertTokenizer.from_pretrained(cam_path)
        model.eval()
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        model.to(device)
        return model, tokenizer, device
    except Exception as e:
        st.warning(f"CamemBERT (sentiment) load error: {e}")

    return None, None, 'cpu'


@st.cache_resource
def load_qa_model():
    """CamemBERT fine-tuned on FQuAD/PIAF for extractive QA.
    Returns a callable that mimics pipeline('question-answering') interface."""
    import torch
    from transformers import CamembertTokenizerFast, CamembertForQuestionAnswering

    model_name = "etalab-ia/camembert-base-squadFR-fquad-piaf"
    tokenizer = CamembertTokenizerFast.from_pretrained(model_name)
    model = CamembertForQuestionAnswering.from_pretrained(model_name)
    model.eval()

    def qa_predict(question: str, context: str):
        """Extract answer span from context given a question."""
        inputs = tokenizer(
            question, context,
            return_tensors="pt", truncation=True,
            max_length=384, return_offsets_mapping=True
        )
        offset_mapping = inputs.pop("offset_mapping")[0]

        with torch.no_grad():
            outputs = model(**inputs)

        start_logits = outputs.start_logits[0]
        end_logits = outputs.end_logits[0]

        # Find best start/end positions (skip [CLS] and question tokens)
        input_ids = inputs["input_ids"][0]
        sep_idx = (input_ids == tokenizer.sep_token_id).nonzero(as_tuple=True)[0]
        ctx_start = int(sep_idx[0]) + 1 if len(sep_idx) > 0 else 1

        start_logits[:ctx_start] = -float('inf')
        end_logits[:ctx_start] = -float('inf')

        start_idx = int(start_logits.argmax())
        end_idx = int(end_logits.argmax())

        if end_idx < start_idx:
            end_idx = start_idx

        # Compute confidence score
        start_probs = torch.softmax(start_logits, dim=-1)
        end_probs = torch.softmax(end_logits, dim=-1)
        score = float(start_probs[start_idx] * end_probs[end_idx])

        # Extract answer text using offset mapping
        start_char = int(offset_mapping[start_idx][0])
        end_char = int(offset_mapping[end_idx][1])
        answer = context[start_char:end_char]

        return {"answer": answer, "score": score, "start": start_char, "end": end_char}

    return qa_predict


@st.cache_resource
def load_lime():
    from lime.lime_text import LimeTextExplainer
    return LimeTextExplainer(class_names=['1★', '2★', '3★', '4★', '5★'])


# ═══════════════════════════════════════════════════════════════════════
# GENERATION
# ═══════════════════════════════════════════════════════════════════════

def generate_answer(prompt: str, max_tokens: int = 300,
                    system_prompt: str = None) -> str:
    """Generate text via Groq API (gpt-oss-120b)."""

    groq_key = os.environ.get('GROQ_API_KEY', '')
    if not groq_key:
        return ("No GROQ_API_KEY found. Please add your key to the .env file "
                "(free at console.groq.com).")

    try:
        from groq import Groq
        client = Groq(api_key=groq_key)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Generation error: {e}"
