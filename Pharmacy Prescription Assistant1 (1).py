# To run this code you need to install the following dependencies:
# pip install google-genai

import base64
import os
from google import genai
from google.genai import types


def generate():
    client = genai.Client(
        api_key="AIzaSyA9-urcmhVwt0CW8ZWLq7gPJWTuNC1d3To")
    

    model = "gemini-3-flash-preview"
    contents = [
        types.Content(
            role="PharmacyHelper",
            parts=[
                types.Part.from_text(text="""INSERT_INPUT_HERE""")
            ],
        )
    ]
    tools = [
        types.Tool(googleSearch=types.GoogleSearch(
        ))
    ]
    generate_content_config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_level="MEDIUM",
        ),
        tools=tools,
    )

    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        print(chunk.text, end="")
        
import streamlit as st
from google import genai
from google.genai import types

# -----------------
# API CLIENT
# --------------------
client = genai.Client(api_key="AIzaSyA9-urcmhVwt0CW8ZWLq7gPJWTuNC1d3To")  # replace with your real key

# --------------------
# PAGE CONFIG
# --------------------
st.set_page_config(
    page_title="Pharmacy Prescription Assistant",
    layout="centered"
)

# --------------------
# MEDICAL UI + ANIMATIONS (CSS)
# --------------------
st.markdown("""
<style>

/* Background */
.stApp {
    background: linear-gradient(135deg, #f0f8ff, #e6f7ff);
}

/* Heartbeat title */
@keyframes heartbeat {
    0% { transform: scale(1); }
    25% { transform: scale(1.05); }
    40% { transform: scale(1); }
    60% { transform: scale(1.05); }
    100% { transform: scale(1); }
}

.med-title {
    animation: heartbeat 2.5s infinite;
    color: #0b5394;
    font-weight: 700;
    text-align: center;
}

/* Chat message animation */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.chat-msg {
    animation: fadeInUp 0.4s ease-in-out;
}

/* Chat input glow */


/* Sidebar medical look */
section[data-testid="stSidebar"] {
    background-color: #eaf4ff;
}

</style>
""", unsafe_allow_html=True)

# --------------------
# TITLE
# --------------------
st.markdown(
    "<h1 class='med-title'>💊 Pharmacy Prescription Assistant</h1>",
    unsafe_allow_html=True
)

# --------------------
# SESSION STATE
# --------------------
if "chats" not in st.session_state:
    st.session_state.chats = []

if "current_chat" not in st.session_state:
    st.session_state.current_chat = []

if "selected_chat" not in st.session_state:
    st.session_state.selected_chat = None

# --------------------
# SIDEBAR
# --------------------
with st.sidebar:
    st.title("🩺 Dashboard")

    if st.button("➕ New Chat"):
        if st.session_state.current_chat and st.session_state.selected_chat is None:
            st.session_state.chats.append(st.session_state.current_chat)

        st.session_state.current_chat = []
        st.session_state.selected_chat = None
        st.rerun()

    st.title("🕘 Chat History")

    for i, chat in enumerate(st.session_state.chats):
        title = chat[0]["content"][:30] + "..."
        if st.button(title, key=f"chat_{i}"):
            st.session_state.selected_chat = i
            st.session_state.current_chat = chat.copy()

    st.divider()

    if st.button("🗑 Clear All"):
        st.session_state.chats = []
        st.session_state.current_chat = []
        st.session_state.selected_chat = None
        st.rerun()

# --------------------
# DISPLAY CHAT
# --------------------
for msg in st.session_state.current_chat:
    with st.chat_message(msg["role"]):
        st.markdown(
            f"<div class='chat-msg'>{msg['content']}</div>",
            unsafe_allow_html=True
        )

# --------------------
# CHAT INPUT
# --------------------
query = st.chat_input("Ask a pharmacy-related question...")

if query:
    st.session_state.current_chat.append({
        "role": "user",
        "content": query
    })

    contents = [
        types.Content(
            role="system",
            parts=[types.Part.from_text(text="""
You are a Pharmacy Information Assistant designed to provide GENERAL, NON-CLINICAL information about medicines.

YOUR ROLE:
- Explain basic information about medicines such as:
  • Common use (high-level)
  • General purpose or category
  • Storage conditions
  • Handling and safety precautions
  • Regulatory or labeling info

STRICT SAFETY RULES:
- DO NOT provide dosage, strength, frequency, or duration
- DO NOT recommend medicines to individuals
- DO NOT diagnose or suggest treatment
- DO NOT personalize advice

If dosage or medical advice is asked:
Politely respond:
"For dosage or medical advice, please consult a licensed doctor or pharmacist."

Tone: professional, calm, concise (1–3 sentences)
""")]
        ),
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=query)]
        )
    ]

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=contents,
        config=types.GenerateContentConfig(temperature=0.2)
    )

    answer = response.text

    st.session_state.current_chat.append({
        "role": "assistant",
        "content": answer
    })

    if st.session_state.selected_chat is not None:
        st.session_state.chats[st.session_state.selected_chat] = st.session_state.current_chat

    st.rerun()
