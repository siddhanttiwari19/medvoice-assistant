# 🩺 MedVoice — Medical Information Voice Assistant

> An AI-powered medical information assistant that lets users ask general health-related questions through **text or voice**.

MedVoice combines **Large Language Models, live medical information retrieval, speech-to-text, and text-to-speech** to create an interactive and accessible medical information experience.

> ⚠️ **Disclaimer:** MedVoice provides educational information only. It is not a substitute for professional medical advice, diagnosis, or treatment.

---
<img width="2508" height="1264" alt="image" src="https://github.com/user-attachments/assets/3b74a9ec-393e-41ac-a020-a0787b81f6ed" />


## ✨ Features

- 💬 **Text-Based Questions** — Ask medical questions through an interactive chat interface.
- 🎙️ **Voice Input** — Speak your questions directly through your browser.
- 🤖 **AI-Powered Responses** — Uses an LLM through OpenRouter.
- 🏥 **Medical Information Lookup** — Retrieves relevant information from MedlinePlus.
- 🗣️ **Speech-to-Text** — Converts voice recordings into text using Faster Whisper.
- 🔊 **Text-to-Speech** — Converts AI responses into natural speech using Edge TTS.
- 🌐 **Deployable Web Application** — Built with Streamlit and compatible with Streamlit Community Cloud.
- 🔒 **Secure API Key Management** — Supports environment variables and Streamlit Secrets.

---

## 🖥️ User Interface

MedVoice provides a clean and interactive interface where users can:

- Choose between **typing or speaking**
- Ask general medical questions
- View AI-generated responses
- Listen to responses using text-to-speech
- Access educational medical information through a simple chat interface

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| 🐍 Python | Core programming language |
| 🎈 Streamlit | Web application framework |
| 🧠 OpenRouter | LLM API access |
| 🏥 MedlinePlus | Medical information lookup |
| 🎙️ Faster Whisper | Speech-to-text |
| 🔊 Edge TTS | Text-to-speech |
| 🔐 Python Dotenv | Environment variable management |

---

## 🏗️ System Architecture

```text
                 ┌───────────────────┐
                 │       User        │
                 └─────────┬─────────┘
                           │
                 ┌─────────▼─────────┐
                 │   Streamlit UI    │
                 └─────────┬─────────┘
                           │
              ┌────────────┴────────────┐
              │                         │
       ┌──────▼──────┐           ┌──────▼──────┐
       │ Text Input  │           │ Voice Input │
       └──────┬──────┘           └──────┬──────┘
              │                         │
              │                  ┌──────▼──────────┐
              │                  │ Faster Whisper  │
              │                  │ Speech-to-Text  │
              │                  └──────┬──────────┘
              │                         │
              └────────────┬────────────┘
                           │
                 ┌─────────▼─────────┐
                 │  Medical Query    │
                 │    Processing     │
                 └─────────┬─────────┘
                           │
              ┌────────────┴────────────┐
              │                         │
      ┌───────▼────────┐       ┌────────▼────────┐
      │   MedlinePlus  │       │   OpenRouter     │
      │ Live Information│      │       LLM        │
      └───────┬────────┘       └────────┬────────┘
              │                         │
              └────────────┬────────────┘
                           │
                 ┌─────────▼─────────┐
                 │   AI Response     │
                 └─────────┬─────────┘
                           │
                    ┌──────▼──────┐
                    │  Edge TTS   │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │    User     │
                    └─────────────┘
