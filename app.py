"""
Medical Information Voice Assistant — MedVoice UI
---------------------------------------------------
A Streamlit app converted from the original Jupyter notebook, restyled
with a dark, purple/blue "MedVoice" branded theme.

What changed vs the notebook, and why:
- The notebook used `input()` for chat and `sounddevice` to record from a
  local microphone. Neither works on a deployed web server (Streamlit
  Cloud has no local mic). This version uses Streamlit's built-in
  `st.audio_input` widget, which records audio in the *user's browser*
  and works both locally and when deployed.
- The OpenRouter API key is read from `st.secrets` (for Streamlit Cloud)
  and falls back to a local `.env` file (for VS Code) via python-dotenv.
- The single input() -> tool loop -> print() flow from the notebook is
  wrapped in a proper chat UI with history, avatars, and timestamps.

Note on styling: the dark/purple theme itself comes from
`.streamlit/config.toml` (put that file next to this one). This file adds
a bit of extra CSS on top for the gradient title, sidebar brand, and chat
bubble spacing. A Streamlit app can get close to a custom web design but
can't be pixel-identical to a hand-built React UI — some things (floating
gradient orbs, per-message copy/like/dislike with real backend actions)
are simplified or left decorative.
"""

import asyncio
import os
import tempfile
import uuid
from datetime import datetime

import edge_tts
import requests
import streamlit as st
import xml.etree.ElementTree as ET
from dotenv import load_dotenv
from faster_whisper import WhisperModel
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openrouter import ChatOpenRouter

# --------------------------------------------------------------------------
# Config / secrets
# --------------------------------------------------------------------------

load_dotenv()  # loads .env when running locally in VS Code


def get_api_key() -> str | None:
    """Read the OpenRouter key from Streamlit secrets first (cloud),
    then fall back to the environment / .env file (local dev)."""
    try:
        return st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        return os.getenv("OPENROUTER_API_KEY")


OPENROUTER_API_KEY = get_api_key()

st.set_page_config(
    page_title="MedVoice — AI Medical Assistant",
    page_icon="🩺",
    layout="centered",
)

# --------------------------------------------------------------------------
# Custom CSS (on top of the theme set in .streamlit/config.toml)
# --------------------------------------------------------------------------

st.markdown(
    """
    <style>
    .medvoice-brand-title {
        font-size: 1.35rem;
        font-weight: 800;
        background: linear-gradient(90deg, #a78bfa, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .medvoice-brand-sub {
        color: #9ca3af;
        font-size: 0.8rem;
        margin-top: -6px;
    }
    .medvoice-hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1.15;
        margin-bottom: 0.4rem;
    }
    .medvoice-hero-title .gradient {
        background: linear-gradient(90deg, #a78bfa, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .medvoice-banner {
        background: rgba(124, 58, 237, 0.12);
        border: 1px solid rgba(124, 58, 237, 0.35);
        border-radius: 10px;
        padding: 10px 14px;
        font-size: 0.85rem;
        color: #d1d5db;
        margin-bottom: 1.2rem;
    }
    .medvoice-timestamp {
        color: #6b7280;
        font-size: 0.72rem;
        margin-bottom: 2px;
    }
    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(124, 58, 237, 0.25);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Sidebar: brand, nav, input method, about
# --------------------------------------------------------------------------

with st.sidebar:
    st.markdown('<p class="medvoice-brand-title">🩺 MedVoice</p>', unsafe_allow_html=True)
    st.markdown('<p class="medvoice-brand-sub">AI Medical Assistant</p>', unsafe_allow_html=True)
    st.markdown("---")

    nav = st.radio(
        "Navigate",
        ["Ask a Question", "History", "Saved"],
        label_visibility="collapsed",
    )

    st.markdown("**Input method**")
    input_mode = st.radio(
        "Input method",
        ["Type", "Speak"],
        horizontal=True,
        label_visibility="collapsed",
    )

    st.markdown("---")
    with st.expander("ℹ️ About", expanded=False):
        st.caption(
            "This assistant provides educational medical information only "
            "and does not replace professional medical advice."
        )

if not OPENROUTER_API_KEY:
    st.error(
        "No OPENROUTER_API_KEY found. Add it to a local `.env` file "
        "(for VS Code) or to Streamlit secrets (for the deployed app)."
    )
    st.stop()

SYSTEM_PROMPT = """
You are a medical information voice assistant.

Your job is to provide general educational medical information.

Important rules:
- Do not diagnose diseases.
- Do not prescribe medicines.
- Do not replace a healthcare professional.
- Use information retrieved from the medical information tool.
- Since your response will be spoken aloud, keep the answer concise.
- Use simple language.
- Do not use Markdown.
- Avoid long lists.
"""

# --------------------------------------------------------------------------
# Tool: MedlinePlus lookup (unchanged from the notebook)
# --------------------------------------------------------------------------


@tool
def medical_information(topic: str) -> str:
    """
    Search MedlinePlus for general medical information about a topic.
    Provides educational information only and does not diagnose or prescribe.
    """
    url = "https://wsearch.nlm.nih.gov/ws/query"
    params = {"db": "healthTopics", "term": topic, "retmax": 3, "rettype": "brief"}

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        root = ET.fromstring(response.text)

        results = []
        for document in root.findall(".//document"):
            title, summary = "", ""
            page_url = document.attrib.get("url", "")

            for content in document.findall("content"):
                name = content.attrib.get("name")
                text = "".join(content.itertext()).strip()
                if name == "title":
                    title = text
                elif name == "full-summary":
                    summary = text

            if title or summary:
                results.append({"title": title, "summary": summary, "url": page_url})

        if not results:
            return f"No medical information found for: {topic}"

        output = f"Medical information from MedlinePlus for '{topic}':\n\n"
        for i, result in enumerate(results, 1):
            output += f"{i}. {result['title']}\n{result['summary']}\nSource: {result['url']}\n\n"

        output += (
            "Important: This information is for educational purposes only. "
            "It does not provide a diagnosis or medical prescription."
        )
        return output

    except requests.RequestException as e:
        return f"Unable to access MedlinePlus: {str(e)}"
    except ET.ParseError:
        return "Unable to process the medical information returned by MedlinePlus."


# --------------------------------------------------------------------------
# Cached resources (loaded once per session, not on every rerun)
# --------------------------------------------------------------------------


@st.cache_resource(show_spinner=False)
def load_model():
    model = ChatOpenRouter(
        model="z-ai/glm-5.3-flash",
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
        temperature=0,
    )
    return model.bind_tools([medical_information])


@st.cache_resource(show_spinner=False)
def load_whisper():
    # "base" keeps memory usage reasonable on free-tier cloud hosting.
    # Use "small" or "medium" locally if you want better accuracy.
    return WhisperModel("base", device="cpu", compute_type="int8")


model_with_tools = load_model()


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def _extract_text(content) -> str:
    """Some models return `content` as a plain string; others (especially
    after tool calls) return a list of content blocks. Normalize either
    into plain text so we never pass None/empty to the UI or the TTS
    engine."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                parts.append(block.get("text", ""))
        return " ".join(p for p in parts if p).strip()
    return str(content or "").strip()


def transcribe_audio(audio_bytes: bytes) -> str:
    whisper_model = load_whisper()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    segments, _ = whisper_model.transcribe(tmp_path)
    text = " ".join(segment.text.strip() for segment in segments)
    os.remove(tmp_path)
    return text.strip()


def ask_assistant(user_text: str) -> str:
    messages = [
        HumanMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_text),
    ]

    response = model_with_tools.invoke(messages)

    if response.tool_calls:
        messages.append(response)
        for tool_call in response.tool_calls:
            if tool_call["name"] == "medical_information":
                tool_result = medical_information.invoke(tool_call["args"])
                messages.append(
                    ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"])
                )
        final_response = model_with_tools.invoke(messages)
        answer = _extract_text(final_response.content)
    else:
        answer = _extract_text(response.content)

    if not answer:
        answer = "I couldn't generate a response for that. Could you rephrase your question?"

    return answer


async def _generate_voice(text: str, path: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice="en-IN-NeerjaNeural")
    await communicate.save(path)


def generate_voice(text: str) -> str | None:
    if not text.strip():
        return None
    # Unique filename per response so the browser doesn't reuse/cache a
    # stale or empty audio file from a previous answer.
    filename = f"medical_response_{uuid.uuid4().hex}.mp3"
    path = os.path.join(tempfile.gettempdir(), filename)
    asyncio.run(_generate_voice(text, path))
    return path


def now_stamp() -> str:
    return datetime.now().strftime("%I:%M %p")


# --------------------------------------------------------------------------
# Main content
# --------------------------------------------------------------------------

st.markdown(
    '<div class="medvoice-hero-title">🩺 Medical Information<br>'
    '<span class="gradient">Voice Assistant</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="medvoice-banner">ℹ️ Educational information only. '
    "Always consult a healthcare professional.</div>",
    unsafe_allow_html=True,
)

if nav != "Ask a Question":
    st.info(f"'{nav}' isn't wired up to anything yet — this build only supports live Q&A for now.")
    st.stop()

st.subheader("Ask a question")

if "messages" not in st.session_state:
    st.session_state.messages = []  # list of {"role", "content", "audio_path", "time"}

AVATARS = {"user": "🧑", "assistant": "🩺"}

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=AVATARS.get(msg["role"])):
        if msg.get("time"):
            st.markdown(f'<div class="medvoice-timestamp">{msg["time"]}</div>', unsafe_allow_html=True)
        st.write(msg["content"])
        if msg.get("audio_path"):
            st.audio(msg["audio_path"])

user_text = None

if input_mode == "Type":
    user_text = st.chat_input("Ask about a medical topic...")
else:
    audio_value = st.audio_input("Record your question")
    if audio_value is not None:
        with st.spinner("Transcribing..."):
            user_text = transcribe_audio(audio_value.getvalue())
        st.write(f"**You said:** {user_text}")

if user_text:
    user_time = now_stamp()
    st.session_state.messages.append({"role": "user", "content": user_text, "time": user_time})
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(f'<div class="medvoice-timestamp">{user_time}</div>', unsafe_allow_html=True)
        st.write(user_text)

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        assistant_time = now_stamp()
        st.markdown(f'<div class="medvoice-timestamp">{assistant_time}</div>', unsafe_allow_html=True)
        with st.spinner("Thinking..."):
            answer = ask_assistant(user_text)
        st.write(answer)

        with st.spinner("Generating voice..."):
            audio_path = generate_voice(answer)
        if audio_path:
            st.audio(audio_path)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "audio_path": audio_path,
            "time": assistant_time,
        }
    )