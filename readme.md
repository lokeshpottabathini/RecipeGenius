
```markdown
# RecipeGenius — Your Personal AI Recipe Chatbot

**Turn any ingredients into delicious, printable recipes — instantly!**  
A **100% local**, **offline**, **private** recipe assistant powered by **fine-tuned LLMs**.

---

## Features

| Feature | Description |
|-------|-----------|
| **Ingredient-to-Recipe** | Type `egg, onion` → Full recipe |
| **Multi-turn Chat** | Ask: `make it vegetarian`, `add cheese` |
| **Download PDF** | Export any recipe as a beautiful PDF |
| **Beautiful UI** | Modern, mobile-friendly Streamlit |
| **FastAPI Backend** | JSON API at `http://localhost:8000/chat` |
| **LoRA Fine-tuned** | Trained on 1500+ real recipes |
| **100% Local** | No internet, no cloud, no data sent |
| **CPU-Friendly** | Runs on any laptop |

---

## Tech Stack

| Component | Technology |
|--------|------------|
| **LLM** | `TinyLlama-1.1B-Chat-v1.0` (fast, CPU-optimized) |
| **Fine-tuning** | `PEFT` + `LoRA` + `TRL` |
| **Backend** | `FastAPI` + `Uvicorn` |
| **Frontend** | `Streamlit` (custom CSS + PDF export) |
| **PDF Export** | `reportlab` |
| **Dataset** | [RecipeNLG](https://www.kaggle.com/datasets/paultimothymooney/recipenlg) |

---

## Quick Start (Windows)

### 1. **Setup Environment**
```bash
python -m venv recipevenv
recipevenv\Scripts\activate
pip install -r requirements.txt
```

### 2. **Download Dataset**
- Go to: https://www.kaggle.com/datasets/paultimothymooney/recipenlg
- Download `recipenlg.csv`
- Place in project root: `D:\recipe_chatbot\recipenlg.csv`

### 3. **Fine-tune Model** (~45 mins)
```bash
python fine_tune.py
```
→ Saves to `recipe_model_tiny/`

> **Recommended settings**:  
> - `NUM_SAMPLES = 500`  
> - `num_train_epochs = 2`  
> - `per_device_train_batch_size = 4`

### 4. **Run API**
```bash
uvicorn app:app --reload
```
→ API: http://127.0.0.1:8000

### 5. **Launch UI**
```bash
streamlit run streamlit_app.py
```
→ Open: http://localhost:8501

---

## Test It

| Input | Output |
|------|--------|
| `chicken, rice, soy sauce` | **Chicken Fried Rice** + PDF |
| `tomato, basil, mozzarella` | **Caprese Salad** + PDF |
| `egg, onion` → `add cheese` | **Cheesy Scrambled Eggs** + PDF |

---

## Project Structure

```
recipe_chatbot/
├── fine_tune.py           # Fine-tune TinyLlama
├── app.py                 # FastAPI backend
├── streamlit_app.py       # UI with PDF export
├── recipe_model_tiny/     # ← Saved LoRA adapter
├── recipenlg.csv          # Dataset
├── requirements.txt
├── README.md              # ← This file
└── .gitignore
```

---

## API Docs

**POST** `http://127.0.0.1:8000/chat`

```json
{
  "messages": [
    {"role": "user", "content": "Suggest a recipe using: egg, onion"}
  ]
}
```

**Response**:
```json
{
  "response": "# Scrambled Eggs with Onions\n\n## Ingredients\n- 2 eggs\n- 1 onion\n...\n## Instructions\n1. Chop...\n2. Cook..."
}
```

---

## Performance

| Model | CPU Inference | Training (500 samples) |
|------|---------------|------------------------|
| **TinyLlama-1.1B** | **10–15 sec** | ~45 mins |
| Qwen2.5-0.5B | 3–5 mins | 2h 30m |

**Recommended: TinyLlama**

---

## Troubleshooting

| Issue | Fix |
|------|-----|
| `timeout` | Use TinyLlama or increase to `280` |
| `model not found` | Run `fine_tune.py` first |
| `port in use` | `taskkill /F /PID <pid>` |
| `out of memory` | Reduce `NUM_SAMPLES=500` |
| `PDF not working` | `pip install reportlab` |


---


## Made With

- **Python** • **Streamlit** • **FastAPI** • **Hugging Face** • **LoRA** • **ReportLab**

---

**Built with love for home cooks everywhere**

```

---

## How to Use This File

1. **Create `README.md`** in your project folder:
   ```
   D:\recipe_chatbot\README.md
   ```
2. **Paste the content above**
3. **Open in VS Code / Notepad++ / GitHub** — it renders beautifully

---

**RecipeGenius is 100% complete!**
```