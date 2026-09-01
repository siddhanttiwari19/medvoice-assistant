# Medical Information Voice Assistant

A Streamlit chatbot that answers general medical questions (typed or spoken)
using an LLM via [OpenRouter](https://openrouter.ai), a live lookup tool
against [MedlinePlus](https://medlineplus.gov), speech-to-text
([faster-whisper](https://github.com/SYSTRAN/faster-whisper)), and
text-to-speech ([edge-tts](https://github.com/rany2/edge-tts)).

Converted from an original Jupyter notebook prototype into a deployable app.

⚠️ Educational information only — not a diagnosis or prescription.

## Setup (local, VS Code)

1. Create and activate a virtual environment, then install dependencies:
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your OpenRouter API key.
3. Run the app:
   ```
   streamlit run app.py
   ```

## Deploying on Streamlit Community Cloud

1. Push this project to a public (or private) GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with
   GitHub, and create a new app pointing at this repo, branch `main`, and
   file `app.py`.
3. In the app's **Settings → Secrets**, add:
   ```
   OPENROUTER_API_KEY = "your_openrouter_api_key_here"
   ```
4. Deploy.

## Notes on what changed from the notebook

- `input()` and `sounddevice` (local mic) were replaced with Streamlit's
  `st.audio_input`, which records in the browser and works when deployed.
- The Whisper model defaults to `"base"` for lower memory use on free-tier
  hosting; change to `"small"`/`"medium"` in `app.py` for better accuracy
  if running locally or on a bigger instance.