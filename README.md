# KisanTriage

> **VYUH 11.0 — HACK FOR GOOD (Agriculture)**  
> Guided, voice-first crop triage, local weather intelligence, and farm planning for smallholder farmers.

**Live Prototype:** `https://smokeceo.github.io/kisantriage2/?utm_source=chatgpt.com`  
**Judge Access Key (Private AI & Narrator Token):** `kishan123`  
*(No login is required to explore the app. Enter `kishan123` in the **AI assistant / Narrator** panel or the **Private AI access token** field during a crop scan to unlock live AI crop review, photo analysis, translation, and audio narration.)*

---

## Steps to use:
How to use KisanTriage 🌱
1. Open the website: KisanTriage.
2. Register: Go to Market & Plan, create an account, verify your email and log in.
3. Select language: Choose your preferred language from the sidebar.
4. Scan your crop: Select a crop, upload a photo, click Analyze Crop and answer the questions to receive AI guidance.
5. Ask AI: Use the AI Assistant to ask farming-related questions.
6. Use voice input: Click the microphone and speak in your preferred supported language.
7. Listen to answers: Click Read Answer or Read Page to hear the narrator.
8. Check weather: Search your location or enable GPS to view weather forecasts.
9. Plan your budget: Enter farming expenses, expected yield and selling price to calculate estimated profit.
10. Explore schemes: Find government agricultural schemes and visit official websites to apply.
11. Customize: Open Settings to change the theme and accessibility preferences.
Note: No installation is required. AI crop assessments provide preliminary guidance, not confirmed diagnoses.

---

## Problem & Solution

Smallholder farmers (~86% of India's operational holdings) often face delayed access to agricultural extension officers while dealing with 19–43% potential yield losses from pests and diseases. Photo-only disease apps can output misleading labels on blurry or low-light field photos.

**KisanTriage** solves this by guiding farmers through a structured, multilingual intake flow—capturing crop confirmation, growth stage, client-compressed photos, and field observations—to produce an **AI-assisted case summary for expert/KVK review** without claiming an unverified diagnosis.

---

## Judge Quick-Start Guide

1. **Open the prototype:** Visit `https://smokeceo.github.io/kisantriage2/?utm_source=chatgpt.com` (or run locally; see below).
2. **Unlock AI & Narration with Access Key `kishan123`:**
   - Click **AI assistant / Narrator** (bottom/panel button) and enter **`kishan123`** in **Private beta access token** to ask crop questions in 23 Indian languages, upload a crop photo for AI-assisted review, or narrate responses/pages.
   - Or go to **Check my crop** → select a crop → growth stage → upload a photo → enter **`kishan123`** in **Private AI access token** to run **AI crop review**.
   - Alternatively, sign in/register under **Market & Plan → Farm account**.
3. **Test Voice Features:**
   - On the crop selection step, tap **Talk instead** to speak a crop name (e.g., *"Rice"*, *"Cotton"*, *"Wheat"*).
   - Open the **Voice assistant** (`VoiceDesk`) to navigate via voice commands (`home`, `weather`, `scan`, `market`, `schemes`) or hear the weather forecast.
4. **Inspect Presenter Mode (Glass Box):**
   - Append `?demo` to the URL (e.g., `?demo`) to view live workflow state, event logs, and press keys `1`–`6` to jump between demo scenarios.

---

## Core ElevenLabs Integration (Official AI Voice Partner)

ElevenLabs is a core part of KisanTriage's voice-first accessibility for farmers:

- **ElevenLabs `scribe_v1` Speech-to-Text (`POST /api/voice`):**  
  Implemented in `backend/server.py` (`transcribe_with_elevenlabs`) and called from `apps/web/src/lib/api.ts` (`transcribeVoice`). When a farmer taps **Talk instead** on browsers without native `SpeechRecognition` (or when using the Python backend proxy), audio is recorded via `MediaRecorder` (`audio/webm`, `audio/mp4`, or `audio/ogg`) and sent to `https://api.elevenlabs.io/v1/speech-to-text` using model `scribe_v1`. The `ELEVENLABS_API_KEY` is stored strictly on the server via environment variables and never exposed to the browser.
- **Multilingual Voice Navigation & Narration (`FieldTools.tsx`, `Intelligence.tsx`):**  
  Supports voice commands, spoken weather readouts, and AI response narration (`/api/tts` with device `speechSynthesis` fallback and `0.7x–1.5x` speed control) across **23 Indian languages**.

---

## Key Features

- **Guided 6-Step Crop Triage (`apps/web/src/main.tsx`):** Consent → Crop selection (touch or voice) → Readback confirmation → Growth stage → Client-side JPEG photo compression (max 1,024 px) → Field observations & AI-assisted review.
- **23-Language Support (`Intelligence.tsx`, `i18n.ts`):** Automatic Unicode script language detection (`detectLanguage`) and translation fallback (`/api/translate`).
- **Location-Aware Weather & Soil Metrics (`FieldTools.tsx`):** Open-Meteo Geocoding (village/town search in India or browser GPS) with 7-day forecast, soil temperature (6 cm), soil moisture (0–1 cm), and $\text{ET}_0$ evapotranspiration.
- **Farm Budget Calculator (`FarmPlanner.tsx`):** Computes estimated revenue, profit/loss, and break-even price (`₹/kg`) in INR.
- **Scheme Navigation:** Helpers for **PM-KISAN** and **PMFBY** (including an illustrative 72-hour loss-reporting window helper).
- **Farm Account & Scan Persistence (`Account.tsx`, `lib/session.ts`):** Supabase authentication and farm/scan record storage.
- **Deterministic Backend State Engine (`backend/engine.py`):** Enforces consent, crop confirmation, input validation, and no-diagnosis safety rules.

---

## Running Automated Tests

The backend intake state machine is verified by **7 unit tests** in `tests/test_engine.py`:

```bash
python -m unittest discover -s tests -v
```

Test coverage includes:
- `test_full_journey_never_diagnoses` — Verifies a complete triage session finishes without fabricating a disease diagnosis
- `test_consent_declined` — Ensures declining consent terminates the session
- `test_crop_readback_and_rejection` — Verifies rejecting crop readback returns to crop selection
- `test_invalid_answers_do_not_advance` — Prevents invalid inputs from advancing workflow state
- `test_context_validation`, `test_invalid_observation`, `test_unsupported_language` — Validates dates, observation keys, and supported language codes

---

## Local Development

### 1. Frontend (`apps/web`)
```bash
cd apps/web
npm ci
npm run dev
```
Open the local URL in Chrome or Edge. To connect to the local Python backend, set `VITE_API_URL=http://localhost:8001` and `VITE_MOCK=false` before running `npm run build` or `npm run dev`.

### 2. Backend (`backend`)
```bash
export ELEVENLABS_API_KEY="your_elevenlabs_api_key"
python backend/server.py
```
Runs on port `8001` by default (`GET /api/health`, `POST /api/sessions`, `POST /api/voice`).

---

## Libraries, APIs, Templates & AI Tools Used

As required by hackathon guidelines, here is the complete list of third-party libraries, APIs, and tools used in this project:

### Frontend Libraries (`apps/web/package.json`)
- **React 19** (`react`, `react-dom`) & **TypeScript** (`typescript`)
- **Vite** (`vite`, `@vitejs/plugin-react`)
- **Zustand** (`zustand`) — state management
- **i18next / react-i18next** (`i18next`, `react-i18next`) — localization
- **Lucide React** (`lucide-react`) & **Hugeicons** (`@hugeicons/react`, `@hugeicons/core-free-icons`) — iconography
- **Motion** (`motion`) — UI animations
- **Recharts** (`recharts`) — data visualization

### External APIs & Services
- **ElevenLabs Speech-to-Text API** (`scribe_v1` via `https://api.elevenlabs.io/v1/speech-to-text`) — server-proxied voice transcription
- **Cloudflare Workers + Google Gemini API** (`https://kisantriage-api.smokeceo77.workers.dev`) — AI crop Q&A (`/api/chat`), photo review (`/api/assess`), translation (`/api/translate`), and TTS narration (`/api/tts`), gated by access token `kishan123`
- **Open-Meteo API** (`api.open-meteo.com`, `geocoding-api.open-meteo.com`) — weather forecast, soil metrics, and Indian location search
- **Supabase** — user authentication and farm/scan record persistence
- **Web Speech API & MediaRecorder API** — browser voice recognition, device TTS fallback, and audio capture

### AI Coding Assistants
- Used AI coding assistants during prototyping, UI refactoring, and documentation preparation.

---

## Team

- **Member 1:** `Harshvardhan Parekar` — `https://www.linkedin.com/in/harshvardhan-parekar-mit/`
- **Member 2:** `Aryan Basireddy` — `https://www.linkedin.com/in/aryan-basireddy-52b031381/`
- **Member 3:** `Sathvik Genikala` — `https://www.linkedin.com/in/sathvik-genikala-79b566376?utm_source=share_via&utm_content=profile&utm_medium=member_android`
- **Member 4:** `Uday Ranganath` — `https://www.linkedin.com/in/uday-ranganath-0698a1352/`
