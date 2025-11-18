# app.py
# Chat-style Streamlit Medi Intake Assistant
# pip install streamlit langchain-google-genai requests python-dotenv

import requests
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from langchain_core.output_parsers import StrOutputParser

st.set_page_config(page_title="Medi Intake Assistant", page_icon="🩺", layout="centered")

# ====== HARD-CODED API KEY & MODEL ======
GOOGLE_API_KEY = "AIzaSyAz9QKU6mRxDQhhQb8It0tjrGE14U9IQns"  # ← Replace this
MODEL_NAME = "gemini-2.5-flash"

# ====== PROMPTS ======
followup_prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(
        "You are a helpful medical intake assistant. "
        "Ask exactly 5 relevant follow-up questions to understand the user's symptoms better. "
        "Keep them short and conversational. Do not give advice or diagnosis."
    ),
    HumanMessagePromptTemplate.from_template(
        "Name: {name}\nAge: {age}\nSymptoms: {symptoms}\n\nGenerate 5 follow-up questions."
    ),
])

doctor_prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(
        "You are a smart healthcare triage assistant. "
        "You will receive a patient's details, their answers, and a list of doctors. "
        "1. Write a short summary of the case.\n"
        "2. List possible causes (non-diagnostic).\n"
        "3. Suggest what to do next.\n"
        "4. From the provided doctors, recommend the best match (1 or 2) based on their speciality and availability.\n"
        "Be concise, helpful, and reassuring."
    ),
    HumanMessagePromptTemplate.from_template(
        "Patient name: {name}\nAge: {age}\nSymptoms: {symptoms}\n\n"
        "Follow-up Q&A:\n{qa}\n\n"
        "Doctor list:\n{doctors}\n\n"
        "Now write the summary, possible causes, next steps, and recommend the most suitable doctor."
    ),
])

# ====== LLM FACTORY ======
def get_llm():
    try:
        return ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=GOOGLE_API_KEY)
    except Exception as e:
        st.error(f"LLM init error: {e}")
        return None

# ====== STATE ======
if "messages" not in st.session_state:
    st.session_state.messages = []
if "stage" not in st.session_state:
    # stages: 'ask_name' -> 'ask_age' -> 'ask_symptoms' -> 'followups' -> 'done'
    st.session_state.stage = "ask_name"
if "basic" not in st.session_state:
    st.session_state.basic = {"name": "", "age": "", "symptoms": ""}
if "followups" not in st.session_state:
    st.session_state.followups = []  # list of 5 strings
if "followup_idx" not in st.session_state:
    st.session_state.followup_idx = 0
if "answers" not in st.session_state:
    st.session_state.answers = []  # answers to followups
if "final_shown" not in st.session_state:
    st.session_state.final_shown = False

# ====== CHAT HELPERS ======
def add_assistant(msg: str):
    st.session_state.messages.append({"role": "assistant", "content": msg})

def add_user(msg: str):
    st.session_state.messages.append({"role": "user", "content": msg})

def render_history():
    for m in st.session_state.messages:
        with st.chat_message("assistant" if m["role"] == "assistant" else "user"):
            st.markdown(m["content"])

# ====== FLOW CONTROL ======
def ensure_prompt_for_current_stage():
    """If no assistant question is on screen for the current stage, ask it."""
    if st.session_state.stage == "ask_name":
        if not st.session_state.messages or st.session_state.messages[-1]["role"] != "assistant":
            add_assistant("Hi! 👋 What’s your **name**?")
    elif st.session_state.stage == "ask_age":
        if not st.session_state.messages or st.session_state.messages[-1]["role"] != "assistant":
            add_assistant(f"Nice to meet you, **{st.session_state.basic['name']}**. How old are you?")
    elif st.session_state.stage == "ask_symptoms":
        if not st.session_state.messages or st.session_state.messages[-1]["role"] != "assistant":
            add_assistant("Got it. Briefly describe your **main symptoms**.")
    elif st.session_state.stage == "followups":
        # Ask the next follow-up if needed
        idx = st.session_state.followup_idx
        if idx < len(st.session_state.followups):
            q = st.session_state.followups[idx]
            if not st.session_state.messages or st.session_state.messages[-1]["role"] != "assistant":
                add_assistant(q)
        else:
            # All follow-ups answered; produce final result
            produce_final_result()

def generate_followups():
    llm = get_llm()
    if not llm:
        return []
    chain = followup_prompt | llm | StrOutputParser()
    text = chain.invoke({
        "name": st.session_state.basic["name"],
        "age": st.session_state.basic["age"],
        "symptoms": st.session_state.basic["symptoms"],
    })
    # Parse 5 questions
    qs = [q.strip("-• ").strip() for q in text.splitlines() if q.strip()]
    qs = [q if q.endswith("?") else (q + "?") for q in qs]
    if len(qs) < 5:
        qs += ["Could you share any other detail?" for _ in range(5 - len(qs))]
    return qs[:5]

def produce_final_result():
    if st.session_state.final_shown:
        return
    st.session_state.stage = "done"

    # Build Q&A text
    qa_pairs = []
    for q, a in zip(st.session_state.followups, st.session_state.answers):
        qa_pairs.append(f"Q: {q}\nA: {a}")
    qa_text = "\n".join(qa_pairs) if qa_pairs else "No answers."

    # Fetch doctors
    try:
        doctors = requests.get("https://backend-health-connect.vercel.app/doctors", timeout=20).json()
        doctors_text = "\n".join(
            [f"{d['name']} - {d['speciality']['title']} (Available: {d.get('available', 'Unknown')})"
             for d in doctors]
        )
    except Exception as e:
        doctors_text = "No doctors available."
        add_assistant(f"⚠️ Could not fetch doctor list ({e}). I'll proceed without it.")

    # Generate triage summary
    llm = get_llm()
    if not llm:
        add_assistant("Sorry, I couldn't initialize the LLM.")
        st.session_state.final_shown = True
        return

    chain = doctor_prompt | llm | StrOutputParser()
    result = chain.invoke({
        "name": st.session_state.basic["name"],
        "age": st.session_state.basic["age"],
        "symptoms": st.session_state.basic["symptoms"],
        "qa": qa_text,
        "doctors": doctors_text,
    })

    add_assistant("### ✅ Summary & Recommendation\n" + result)
    st.session_state.final_shown = True

# ====== INITIAL PROMPT ======
ensure_prompt_for_current_stage()

# ====== RENDER CHAT HISTORY ======
st.title("🩺 Medi Intake Assistant")
st.caption("Chat-like flow: I ask one question at a time. You reply on the right.")

render_history()

# ====== USER INPUT FIELD ======
if st.session_state.stage != "done":
    prompt = st.chat_input("Type your answer and press Enter…")
else:
    prompt = None

# ====== HANDLE USER REPLY ======
if prompt:
    # Show user's message bubble
    add_user(prompt)

    # Transition logic based on current stage
    if st.session_state.stage == "ask_name":
        st.session_state.basic["name"] = prompt.strip()
        st.session_state.stage = "ask_age"
        add_assistant(f"Thanks, **{st.session_state.basic['name']}**.")
        add_assistant("How old are you?")
    elif st.session_state.stage == "ask_age":
        st.session_state.basic["age"] = prompt.strip()
        st.session_state.stage = "ask_symptoms"
        add_assistant("Thanks. What are your **main symptoms**?")
    elif st.session_state.stage == "ask_symptoms":
        st.session_state.basic["symptoms"] = prompt.strip()
        # Generate 5 follow-up questions
        with st.spinner("Thinking of follow-up questions…"):
            st.session_state.followups = generate_followups()
            st.session_state.followup_idx = 0
            st.session_state.answers = []
        st.session_state.stage = "followups"
        # Ask first follow-up
        add_assistant(st.session_state.followups[0])
    elif st.session_state.stage == "followups":
        # Store answer, move to next follow-up or finish
        st.session_state.answers.append(prompt.strip())
        st.session_state.followup_idx += 1
        if st.session_state.followup_idx < len(st.session_state.followups):
            add_assistant(st.session_state.followups[st.session_state.followup_idx])
        else:
            with st.spinner("Preparing your summary and doctor suggestion…"):
                produce_final_result()

# Re-render after state changes
render_history()

st.markdown("---")
st.caption("⚠️ For informational purposes only. Not medical advice, diagnosis, or treatment.")
