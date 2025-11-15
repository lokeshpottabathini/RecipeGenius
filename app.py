from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"])

BASE_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
MODEL_PATH = "recipe_model_tiny"

print("Loading TinyLlama + LoRA...")
base = AutoModelForCausalLM.from_pretrained(BASE_MODEL, torch_dtype=torch.float32, device_map="cpu")
model = PeftModel.from_pretrained(base, MODEL_PATH)
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model.eval()
print("Ready!")

class ChatRequest(BaseModel):
    messages: List[Dict[str, str]]

@app.post("/chat")
def chat(req: ChatRequest):
    messages = [{"role": "system", "content": "You are a recipe assistant."}] + req.messages
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt")
    
    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=256,
            temperature=0.3,
            do_sample=True,
            repetition_penalty=1.1,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.eos_token_id
        )
    
    response = tokenizer.decode(output[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
    return {"response": response}

@app.get("/")
def root():
    return {"message": "TinyLlama Recipe Bot Ready!"}