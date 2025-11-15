import streamlit as st
import requests
import time
import re
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO
import os
os.environ["STREAMLIT_SERVER_FILE_WATCHER_TYPE"] = "none"


st.set_page_config(page_title="RecipeGenius", page_icon="Cooking Pot", layout="centered")


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700&family=Open+Sans:wght@300;400;600&display=swap');
    
    .main { 
        background: linear-gradient(135deg, #fff8e1 0%, #fad7a0 100%); 
        padding: 3rem; 
        border-radius: 32px; 
        box-shadow: 0 15px 50px rgba(0,0,0,0.15);
    }
    .title { 
        font-family: 'Montserrat', sans-serif; 
        font-size: 4rem; 
        text-align: center; 
        color: #d63031; 
        margin-bottom: 0.5rem; 
        text-shadow: 3px 3px 6px rgba(0,0,0,0.1);
    }
    .subtitle { 
        text-align: center; 
        color: #636e72; 
        font-size: 1.4rem; 
        font-weight: 300;
        margin-bottom: 3rem;
    }
    .chat-input { 
        position: fixed; 
        bottom: 0; left: 0; right: 0; 
        background: white; 
        padding: 2rem; 
        box-shadow: 0 -10px 35px rgba(0,0,0,0.18);
        border-top: 1px solid #eee;
        border-radius: 28px 28px 0 0;
    }
    .recipe-card {
        background: white;
        border-radius: 24px;
        padding: 2.2rem;
        margin: 2rem 0;
        box-shadow: 0 14px 40px rgba(0,0,0,0.14);
        border: 1px solid #f8d7da;
        transition: all 0.4s ease;
    }
    .recipe-card:hover { 
        transform: translateY(-8px); 
        box-shadow: 0 20px 50px rgba(0,0,0,0.2); 
        border-color: #e17055;
    }
    .recipe-title { 
        font-family: 'Montserrat', sans-serif;
        font-size: 2.6rem; 
        color: #e17055; 
        margin-bottom: 1.5rem;
        font-weight: 700;
        text-align: center;
        border-bottom: 3px solid #fab1a0;
        padding-bottom: 10px;
    }
    .section-title { 
        font-size: 1.6rem; 
        color: #d63031; 
        font-weight: 600; 
        margin: 2rem 0 1rem;
        border-left: 5px solid #fd79a8;
        padding-left: 12px;
    }
    .ingredient-list, .instruction-list {
        font-family: 'Open Sans', sans-serif;
        font-size: 1.15rem;
        line-height: 1.9;
        color: #2d3436;
        padding-left: 1.2rem;
    }
    .ingredient-list p, .instruction-list p {
        margin: 0.4rem 0;
    }
    .footer { 
        text-align: center; 
        margin-top: 6rem; 
        color: #636e72; 
        font-size: 1rem; 
        font-style: italic;
    }
    .stButton > button {
        background: #e17055 !important;
        color: white !important;
        border-radius: 16px !important;
        font-weight: 700 !important;
        height: 3.5rem !important;
        font-size: 1.1rem !important;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='title'>RecipeGenius</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Your Personal AI Chef • Instant Recipes • PDF Export</p>", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### How to Use")
    st.markdown("1. Enter ingredients\n2. Get **full recipe**\n3. **Download PDF**")
    st.markdown("---")
    st.markdown("**Model**: TinyLlama 1.1B\n**Local • Private • Fast**")
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


def extract_title(text):
    match = re.search(r"# (.+)", text)
    return match.group(1).strip() if match else "Delicious Recipe"

def generate_pdf(markdown_text):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=1.5*inch)
    styles = getSampleStyleSheet()
    story = []

    title = extract_title(markdown_text)
    story.append(Paragraph(title, ParagraphStyle('Title', parent=styles['Title'], fontSize=36, spaceAfter=50, alignment=1, textColor='#e17055')))
    
    ing_match = re.search(r"## Ingredients\n([\s\S]*?)(?:\n##|$)", markdown_text)
    if ing_match:
        story.append(Paragraph("Ingredients", styles['Heading2']))
        for line in ing_match.group(1).strip().split('\n'):
            if line.strip().startswith('-'):
                story.append(Paragraph(f"• {line.strip()[1:].strip()}", styles['Normal']))
        story.append(Spacer(1, 25))

    inst_match = re.search(r"## Instructions\n([\s\S]*)", markdown_text)
    if inst_match:
        story.append(Paragraph("Instructions", styles['Heading2']))
        for line in inst_match.group(0).strip().split('\n')[1:]:
            if line.strip() and re.match(r'^\d+\.', line.strip()):
                story.append(Paragraph(line.strip(), styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer, title

def render_recipe(response):
    title = extract_title(response)

    
    ingredients = []
    for line in response.split('\n'):
        if line.strip().startswith('-'):
            ingredients.append(f"<p>• {line.strip()[1:].strip()}</p>")

    
    instructions = []
    for line in response.split('\n'):
        if re.match(r'^\d+\.', line.strip()):
            instructions.append(f"<p>{line.strip()}</p>")

    return f"""
    <div class='recipe-card'>
        <div class='recipe-title'>{title}</div>
        
        <div class='section-title'>Ingredients</div>
        <div class='ingredient-list'>
            {''.join(ingredients)}
        </div>
        
        <div class='section-title'>Instructions</div>
        <div class='instruction-list'>
            {''.join(instructions)}
        </div>
    </div>
    """


if "messages" not in st.session_state:
    st.session_state.messages = []


for i, msg in enumerate(st.session_state.messages):
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(f"**You:** {msg['content']}")
    else:
        with st.container():
            st.html(render_recipe(msg['content']))  
            
            col1, col2 = st.columns([3,1])
            with col2:
                if st.button("PDF", key=f"pdf_{i}", use_container_width=True):
                    with st.spinner("Generating PDF..."):
                        pdf_buffer, pdf_title = generate_pdf(msg['content'])
                        st.download_button(
                            label="Download",
                            data=pdf_buffer,
                            file_name=f"{pdf_title}.pdf",
                            mime="application/pdf",
                            key=f"dl_{i}"
                        )


with st.container():
    st.markdown("<div class='chat-input'>", unsafe_allow_html=True)
    user_input = st.chat_input("Enter ingredients (e.g., egg, onion, cheese)")
    st.markdown("</div>", unsafe_allow_html=True)

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(f"**You:** {user_input}")

    with st.chat_message("assistant"):
        with st.spinner("Cooking up your recipe..."):
            try:
                full_msgs = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
                start = time.time()
                response = requests.post(
                    "http://127.0.0.1:8000/chat",
                    json={"messages": full_msgs},
                    timeout=280
                ).json()["response"]
                elapsed = time.time() - start

                st.html(render_recipe(response))  
                st.caption(f"Generated in {elapsed:.1f}s")

                st.session_state.messages.append({"role": "assistant", "content": response})

                col1, col2 = st.columns([3,1])
                with col2:
                    if st.button("PDF", key="pdf_new", use_container_width=True):
                        with st.spinner("Generating PDF..."):
                            pdf_buffer, pdf_title = generate_pdf(response)
                            st.download_button(
                                label="Download PDF",
                                data=pdf_buffer,
                                file_name=f"{pdf_title}.pdf",
                                mime="application/pdf",
                                key="dl_new"
                            )
            except Exception as e:
                st.error(f"API Error: {e}")

st.markdown("<div class='footer'>RecipeGenius • Local • Private • Made with Love</div>", unsafe_allow_html=True)
