# NLP Insurance Intelligence

## Demo on Youtube

[![Démo NLP Insurance Intelligence](https://img.youtube.com/vi/5UQVF2b2xSI/maxresdefault.jpg)](https://youtu.be/5UQVF2b2xSI)

## Key Features

- **Dashboard:** Interactive overview of the review corpus: rating distribution, sentiment by insurer and product, volume over time, review length distribution, topic analysis, and a filterable review browser (by sentiment, stars, keyword).
- **Prediction:** Star rating, sentiment, and category prediction for any review (CamemBERT for stars and sentiment, TF-IDF + Logistic Regression for categories).
- **Explainability:** LIME perturbation analysis and TF-IDF coefficient decomposition to understand which words drive predictions. Uses the LR model for real-time explanations.
- **Summary:** Per-insurer analysis with KPIs, topic breakdown, and an LLM-generated synthesis from a stratified sample of positive, negative, and neutral reviews.
- **Semantic Search:** Review retrieval via sentence embedding similarity (context-based, not keyword matching).
- **RAG (Retrieval-Augmented Generation):** Ask questions and get documented answers grounded in the actual review corpus.
- **QA (Question/Answering):** Two modes: extractive QA (span extraction from a specific review using CamemBERT fine-tuned on FQuAD/PIAF) and analytical QA (structured queries over the dataset: best/worst insurer, statistics, model performance).

---

## Setup & Installation

### 1. Prerequisites

Make sure you have Python installed. A virtual environment is recommended.

1. **Install PyTorch:** Follow the official instructions at [pytorch.org](https://pytorch.org/get-started/locally/) for your OS and hardware.

2. **Install dependencies:**
```bash
pip install streamlit pandas numpy scikit-learn transformers sentence-transformers huggingface-hub groq lime plotly
```

### 2. Configuration (`.env`)

The app uses the Groq API for LLM features (Summary, RAG). Create a `.env` file at the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Running the Application
```bash
streamlit run app.py
```

> **Note:** On the first launch, the app downloads its dataset and models (CamemBERT, etc.) from Hugging Face Hub ([Dataset](https://huggingface.co/datasets/thibz7892/Dataset_Projet_NLP_2), [Models](https://huggingface.co/thibz7892/NLP_camembert_star_prediction)). This may take a few minutes. Subsequent startups are instant (cached locally).

---

## Technical Architecture

- **Interface:** [Streamlit](https://streamlit.io/) with [Plotly](https://plotly.com/) charts
- **LLM:** `gpt-oss-120b` via [Groq](https://console.groq.com/)
- **Cloud Storage:** [Hugging Face Hub](https://huggingface.co/)
- **Classification Models:**
  - Star rating: CamemBERT fine-tuned (53.8% acc, 0.498 F1)
  - Sentiment: CamemBERT fine-tuned (90.0% acc, 0.729 F1)
  - Categories: TF-IDF + Logistic Regression (75% acc, 8 classes)
- **QA:** `etalab-ia/camembert-base-squadFR-fquad-piaf` (extractive) + structured data queries (analytical)
- **Explainability:** LIME + TF-IDF coefficients (via LR model)
- **Semantic Search:** `all-MiniLM-L6-v2` sentence embeddings
