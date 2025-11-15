import random
import ast
import torch
import pandas as pd
from datasets import Dataset
from peft import LoraConfig, TaskType
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
)
from trl import SFTTrainer
import os


MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
OUTPUT_DIR = "recipe_model_tiny"
NUM_SAMPLES = 500
DATA_FILE = "recipenlg.csv"
random.seed(42)

if not os.path.exists(DATA_FILE):
    raise FileNotFoundError("Download recipenlg.csv from Kaggle!")

print("Loading dataset...")
df = pd.read_csv(DATA_FILE, nrows=NUM_SAMPLES * 3)
df = df.dropna(subset=['title', 'ingredients', 'directions'])
df = df.sample(n=NUM_SAMPLES, random_state=42).reset_index(drop=True)
dataset = Dataset.from_pandas(df)
print(f"Loaded {len(dataset)} samples.")

def format_example(example):
    try:
        ings = ast.literal_eval(example["ingredients"])
    except:
        ings = [i.strip() for i in str(example["ingredients"]).replace('[', '').replace(']', '').replace("'", "").split(',') if i.strip()]
    
    subset_ings = random.sample(ings, min(len(ings)//2, len(ings)))
    user_content = f"Suggest a recipe using: {', '.join(subset_ings)}"
    
    title = str(example["title"]).strip() or "Recipe"
    full_ings = "\n".join(f"- {i}" for i in ings)
    
    try:
        dirs = ast.literal_eval(example["directions"])
    except:
        dirs = [d.strip() for d in str(example["directions"]).replace('[', '').replace(']', '').split('.') if len(d) > 10]
    dirs = dirs[:8]
    steps = "\n".join(f"{i+1}. {d}" for i, d in enumerate(dirs))
    
    assistant_content = f"# {title}\n\n## Ingredients\n{full_ings}\n\n## Instructions\n{steps}"
    
    return {
        "messages": [
            {"role": "system", "content": "You are a recipe assistant."},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": assistant_content},
        ]
    }

print("Formatting...")
formatted = [format_example(ex) for ex in dataset]
dataset = Dataset.from_list(formatted)

print("Loading TinyLlama...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float32,
    device_map="cpu"
)

tokenizer.model_max_length = 512

peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=16,
    lora_alpha=32,
    lora_dropout=0.1,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]
)

def formatting_func(ex):
    return tokenizer.apply_chat_template(ex["messages"], tokenize=False, add_generation_prompt=False)

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=2,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=2,
    learning_rate=2e-4,
    fp16=False,
    logging_steps=10,
    save_steps=100,
    report_to=None,
)

trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    peft_config=peft_config,
    tokenizer=tokenizer,
    formatting_func=formatting_func,
    args=training_args,
)

print("Fine-tuning TinyLlama...")
trainer.train()
trainer.save_model(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)
print(f"Saved to {OUTPUT_DIR}")