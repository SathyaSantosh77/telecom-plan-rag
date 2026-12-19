# Telecom Plan Advisor – (RAG-LLM) based Question Answering System

[![Model](https://img.shields.io/badge/Model-Hugging%20Face-blue)](https://huggingface.co/Sathya77/Telecom_Plan_RAG_based)

Telecom Plan Advisor is a **Retrieval-Augmented Generation (RAG)** system that helps users compare and choose wireless plans from **Bell, Virgin Plus, and Lucky Mobile**. 
It combines **FAISS vector search** (MiniLM embeddings) with a lightweight **seq2seq LLM** (`LaMini-Flan-T5-783M`, the model used in the notebook) to answer plan-related questions in natural language.

## Architecture

```mermaid
flowchart LR
    Q[User question] --> E[MiniLM sentence embedding]
    Q --> L[Limits in the question:<br/>provider, price, BYOD, hotspot, region]
    L --> F[Plans that meet the limits]
    P[(telecom_plans.csv)] --> F
    P --> I[Embed plans once] --> R
    F --> R
    E --> R[Cosine search over plan embeddings]
    R --> C[Top-k matching plans]
    C --> G[Flan-T5 prompt: question + plans]
    Q --> G
    G --> A[Answer grounded in the plans]
```

## How it works
- **Filter**: limits stated in the question (provider, price, own device or financing, hotspot, region, student) are
  checked on the plan table. Text similarity cannot compare numbers, so on its own it offers a $62 plan for "under $60".
- **Retrieve**: cosine search ranks the plans that pass ("cheapest" questions are ordered by price). The notebook
  uses FAISS for this; `ask.py` does the same exact search in NumPy.
- **Generate**: LLM produces a concise, friendly answer grounded in retrieved plans.  
- **Evaluate**: System performance measured with BLEU, ROUGE, and BERTScore.

# Datasets:
- Synthetic Wireless Plans Dataset (curated from Bell, Virgin Plus and Lucky Mobile)

## Plan data

`telecom_plans.csv` holds **125 plans**: Lucky Mobile 50, Virgin Plus 39 and Bell 36. Columns: Provider, Plan Name,
Price, Data, BYOD, Contract, Hotspot and Notes. Prices and plans are a curated snapshot, not live data.

## Quickstart

```bash
pip install -r requirements.txt
python ask.py "best BYOD plan from Virgin Plus under $60" --show-plans
```

`ask.py` follows the notebook, with the limits applied before the search: each plan becomes a sentence, all sentences are embedded with
all-MiniLM-L6-v2, the closest plans that meet the question's limits are retrieved by cosine similarity, and LaMini-Flan-T5-783M
writes the answer from those plans only.

## 📊 Retrieval check

`python evaluate_retrieval.py` asks 12 questions that each state at least one limit, and checks the top 5 plans:

| Retrieval | Plans that meet every limit |
|---|---|
| Similarity only (the notebook) | 43% |
| Limits + similarity (`ask.py`) | **97%** |

The remaining 3% come from wording the parser does not know yet, such as "I don't want to pay more than $30".

## 📊 Answer evaluation (from the notebook)

BLEU: 0.46

ROUGE-1: 0.57

ROUGE-2: 0.35

ROUGE-L: 0.40

BERTScore-F1: 0.93

- The system was evaluated on a small set of plan-related queries using BLEU, ROUGE, and BERTScore.  
- Sample results show **strong semantic similarity** between generated answers and reference plan descriptions, with **BERTScore F1 around 0.9+**.  

> Note: BLEU/ROUGE are conservative for free-form LLM outputs, and exact values may vary depending on the test set and chosen base model.


## Limitations

- Works only on the dataset in this repository (does not fetch live pricing).
- The "Expanded" rows (regional, student and promo variants) are synthetic, so some prices do not match the plan's
  name: "$19 Plan (Promo, Ontario)" costs $35.
- Limits are read with simple patterns, in English only. The answer model can still word a correct plan badly; use
  `--show-plans` to see exactly which plans it was given.

## Repository

| File | What it is |
|---|---|
| `Plan_Advisor_RAG.ipynb` | Embedding the plans with MiniLM, FAISS index, retrieval + generation, BLEU / ROUGE / BERTScore evaluation |
| `ask.py` | Ask a question from the command line |
| `evaluate_retrieval.py` | Check that retrieved plans meet the question's limits |
| `plan_advisor/` | Plan data, limits, retrieval and prompt code, with tests in `tests/` |
| `telecom_plans.csv` | The curated wireless-plan data the notebook loads |

The model files (3.1 GB) are on [Hugging Face](https://huggingface.co/Sathya77/Telecom_Plan_RAG_based).

## Setup

```bash
pip install -r requirements.txt
jupyter notebook Plan_Advisor_RAG.ipynb
```
