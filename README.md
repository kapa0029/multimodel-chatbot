🤖 Universal Chatbot Playground

A Streamlit-based multi-LLM chatbot application that unifies OpenAI, Google Gemini, Groq, and Ollama into a single interface for seamless AI experimentation and comparison.

🚀 Features
🔄 Switch between multiple LLM providers instantly
🧠 Supports OpenAI, Gemini, Groq, and local Ollama models
💬 Real-time conversational chat interface
🏠 Run models locally with Ollama or via cloud APIs
🔐 Secure API key handling using environment variables
⚡ Fast and lightweight Streamlit UI
📊 Compare responses across different models

🛠️ Tech Stack
Python 🐍
Streamlit
OpenAI API
Google Gemini API
Groq API
Ollama (local LLM runtime)
dotenv

📦 Installation
git clone https://github.com/your-username/universal-chatbot-playground.git
cd universal-chatbot-playground
Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
Install dependencies
pip install -r requirements.txt

▶️ Run the App
streamlit run app.py
🧠 Ollama Setup (Local Models)

Make sure Ollama is installed and running:
ollama run model_name
ollama serve

choose the model and provider on streamlit app 

📁 Project Structure
.
├── app.py
├── requirements.txt
├── .env
├── README.md
└── utils/
    ├── openai_client.py
    ├── gemini_client.py
    ├── groq_client.py
    └── ollama_client.py
    
💡 Use Cases
Compare LLM performance side-by-side
Build AI prototypes quickly
Test prompts across multiple models
Learn how different LLM APIs behave

⚠️ Note
Ollama must be running locally for local models to work
API keys are required for cloud providers
