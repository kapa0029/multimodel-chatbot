import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from google import genai
from google.genai import types
from groq import Groq
import ollama

# Load environment variables
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="Universal Chatbot Playground",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- App Title ---
st.markdown("<h1 class='gradient-title'>Universal Chatbot</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Interact with OpenAI, Gemini, Groq, and Ollama in one place</p>", unsafe_allow_html=True)

# --- Sidebar Configuration ---
st.sidebar.markdown("### ⚙️ Settings")

# Model providers and their respective models
PROVIDERS = {
    "OpenAI": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
    "Gemini": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash", "gemini-1.5-pro"],
    "Groq": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"],
    "Ollama": ["gemma3", "llama3.1", "mistral", "custom"]
}

selected_provider = st.sidebar.selectbox("Select Provider", list(PROVIDERS.keys()))

# Model Selection
if selected_provider == "Ollama":
    selected_model_base = st.sidebar.selectbox("Select Model", PROVIDERS[selected_provider])
    if selected_model_base == "custom":
        selected_model = st.sidebar.text_input("Enter custom Ollama model name", value="llama3")
    else:
        selected_model = selected_model_base
else:
    selected_model = st.sidebar.selectbox("Select Model", PROVIDERS[selected_provider])

# API Key Config (Sidebar overrides environment variables)
env_openai_key = os.getenv("OPENAI_API_KEY", "")
env_gemini_key = os.getenv("GEMINI_API_KEY", "")
env_groq_key = os.getenv("GROQ_API_KEY", "")
env_ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Contextual settings based on provider
api_keys = {"OpenAI": "", "Gemini": "", "Groq": ""}
ollama_host = "http://localhost:11434"

if selected_provider in ["OpenAI", "Gemini", "Groq"]:
    with st.sidebar.expander("🔑 API Credentials", expanded=True):
        user_openai_key = st.text_input("OpenAI API Key", value=env_openai_key, type="password", help="Overrides env variable if entered here")
        user_gemini_key = st.text_input("Gemini API Key", value=env_gemini_key, type="password", help="Overrides env variable if entered here")
        user_groq_key = st.text_input("Groq API Key", value=env_groq_key, type="password", help="Overrides env variable if entered here")
    
    # Resolve keys
    api_keys["OpenAI"] = user_openai_key if user_openai_key else env_openai_key
    api_keys["Gemini"] = user_gemini_key if user_gemini_key else env_gemini_key
    api_keys["Groq"] = user_groq_key if user_groq_key else env_groq_key

elif selected_provider == "Ollama":
    with st.sidebar.expander("🦙 Ollama Configuration", expanded=True):
        ollama_host = st.text_input("Ollama Host URL", value=env_ollama_host, help="Default is http://localhost:11434")

# Key & connection validation indicators in Sidebar
provider_needs_key = selected_provider in ["OpenAI", "Gemini", "Groq"]
ollama_connected = False

if provider_needs_key:
    if not api_keys[selected_provider]:
        st.sidebar.error(f"❌ Missing {selected_provider} API Key")
    else:
        st.sidebar.success(f"⚡ {selected_provider} ready")
else:
    # Proactively verify Ollama connection
    try:
        ollama_client = ollama.Client(host=ollama_host)
        ollama_client.list()
        st.sidebar.success("⚡ Ollama connection active")
        ollama_connected = True
    except Exception as e:
        st.sidebar.error(f"❌ Connection Refused: Could not connect to Ollama at {ollama_host}. Make sure the Ollama application is running (e.g. run `ollama serve` or open the Ollama app on your Mac).")
        ollama_connected = False

# Clear chat history button
if st.sidebar.button("🧹 Clear Chat History"):
    st.session_state.messages = []
    st.rerun()

# --- Initialize Session State for Chat ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Streaming Generators ---

def stream_openai(model, messages, api_key):
    client = OpenAI(api_key=api_key)
    formatted = [{"role": m["role"], "content": m["content"]} for m in messages]
    stream = client.chat.completions.create(
        model=model,
        messages=formatted,  # type: ignore
        stream=True
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

def stream_gemini(model, messages, api_key):
    client = genai.Client(api_key=api_key)
    contents = []
    for m in messages:
        role = "user" if m["role"] == "user" else "model"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=m["content"])]
            )
        )
    stream = client.models.generate_content_stream(
        model=model,
        contents=contents
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text

def stream_groq(model, messages, api_key):
    client = Groq(api_key=api_key)
    formatted = [{"role": m["role"], "content": m["content"]} for m in messages]
    stream = client.chat.completions.create(
        model=model,
        messages=formatted,  # type: ignore
        stream=True
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

def stream_ollama(model, messages, host):
    formatted = [{"role": m["role"], "content": m["content"]} for m in messages]
    client = ollama.Client(host=host)
    stream = client.chat(
        model=model,
        messages=formatted,
        stream=True
    )
    for chunk in stream:
        if "message" in chunk and "content" in chunk["message"]:
            yield chunk["message"]["content"]

# --- Render Chat History ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Chat Input & Generation Loop ---
if prompt := st.chat_input("Message the assistant..."):
    # Render user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Render assistant message placeholder
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        # Check if provider needs API Key / connection and it's absent
        if provider_needs_key and not api_keys[selected_provider]:
            st.error(f"Please provide an API Key for {selected_provider} in the sidebar credentials panel.")
        elif selected_provider == "Ollama" and not ollama_connected:
            st.error(f"Connection error: Cannot query Ollama. Make sure Ollama is running locally at {ollama_host}.")
        else:
            try:
                # Trigger provider streaming
                if selected_provider == "OpenAI":
                    stream = stream_openai(selected_model, st.session_state.messages, api_keys["OpenAI"])
                elif selected_provider == "Gemini":
                    stream = stream_gemini(selected_model, st.session_state.messages, api_keys["Gemini"])
                elif selected_provider == "Groq":
                    stream = stream_groq(selected_model, st.session_state.messages, api_keys["Groq"])
                elif selected_provider == "Ollama":
                    stream = stream_ollama(selected_model, st.session_state.messages, ollama_host)
                else:
                    raise ValueError(f"Unknown provider: {selected_provider}")
                
                # Write streamed response in real-time
                response_text = st.write_stream(stream)
                
                # Save response to history
                st.session_state.messages.append({"role": "assistant", "content": response_text})
                
            except Exception as e:
                st.error(f"An error occurred while connecting to {selected_provider}: {str(e)}")
