# HimaRakshak — Project Instructions (`GEMINI.md`)

## Project Overview
- **Project:** HimaRakshak — an AI-assisted flood and landslide early-warning and dynamic evacuation system for **all 13 districts of Uttarakhand** (Chamoli, Rudraprayag, Uttarkashi, Tehri Garhwal, Pauri Garhwal, Dehradun, Haridwar, Pithoragarh, Bageshwar, Almora, Champawat, Nainital, Udham Singh Nagar).
- **Goal:** Replace static demo data on the dashboard with real-time live Open-Meteo weather & river feeds, backed by ML models trained on real historical Uttarakhand weather and disaster datasets while keeping our existing FastAPI backend, GIS routing, and React frontend intact.
- **Mode:** Live Open-Meteo weather & river discharge integration for real-time monitoring (planned for Step 5), trained on real historical Uttarakhand disaster datasets.

## OS & Terminal Environment
- **OS & Shell:** Windows PowerShell
- **Python Virtual Environment:** `backend\venv` (run Python with `backend\venv\Scripts\python.exe` from the repo root, or `venv\Scripts\python.exe` from inside `backend\`).

## Beginner Learning Mode
- Explain every new file, library, and command in simple, plain English.
- Always show a short plan and wait for the user's explicit approval before creating or editing any files.

## Strict Rules
1. **No Synthetic Data or Fake Outputs:** Never generate fake or synthetic training data, and never hardcode or fabricate probabilities.
2. **Preserve Existing Modules:** Do not overwrite existing working backend (`backend/app/`) or frontend (`frontend/`) modules unless explicitly asked.
3. **Verify Real Behavior:** Only report commands, tests, and file contents that were actually run and observed.
