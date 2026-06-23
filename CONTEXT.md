# Atlas — CONTEXT.md
> Paste this file at the START of every Claude Code session before doing anything.

---

## One-liner for every Claude Code session

> "You are helping me build Atlas, an AI asset consistency platform. Read this CONTEXT.md fully before writing any code. Check STATUS.md to know what's already built. Only work on the task I specify today — do not refactor or change things not mentioned."

---

## What this project is

**Atlas** is an AI Production Infrastructure Platform — an asset consistency checker for AI-generated media of any type.

It solves one core problem: when studios use AI to generate assets across multiple scenes, the character's face, environment style, prop colors, or art style drifts. Atlas acts as memory + quality control — scoring every new generation against the stored reference.

**Tagline:** "GitHub for AI-generated visuals"

**Current state:** Full-stack working prototype. Backend API + ML scoring engine + vector memory + Next.js frontend. All running locally. Next step is deployment.

---

## Tech Stack

| Layer | Technology | Status |
|---|---|---|
| Backend API | FastAPI (Python) | ✅ Built |
| Face scoring | DeepFace (FaceNet model) | ✅ Built |
| Style scoring | CLIP ViT-B/32 (OpenAI) | ✅ Built |
| Color scoring | OpenCV HSV histograms | ✅ Built |
| Embedding store | ChromaDB (local persistent) | ✅ Built |
| Memory engine | memory.py + profiles.json | ✅ Built |
| Frontend | Next.js + Tailwind CSS | ✅ Built |
| Database | Supabase/PostgreSQL | ⬜ Not yet — using JSON registry for now |
| Deployment | Railway (backend) + Vercel (frontend) | ⬜ Week 5 |

---

## Actual Project Structure (as built)

```
atlas/
├── CONTEXT.md
├── STATUS.md
├── DECISIONS.md
├── TODO.md
├── README.md
└── src/
    ├── backend/
    │   ├── main.py             ← FastAPI app (all endpoints)
    │   ├── scorer.py           ← ML scoring engine (3 models, 4 modes)
    │   ├── memory.py           ← ChromaDB memory engine
    │   ├── profiles/           ← stored reference images per asset
    │   ├── profiles.json       ← asset metadata registry
    │   ├── chroma_db/          ← persistent vector store
    │   ├── requirements.txt
    │   └── venv/               ← Python virtual environment
    │       └── Scripts/
    │           ├── python.exe  ← ALWAYS use this, not plain python
    │           └── pip.exe     ← ALWAYS use this, not plain pip
    └── frontend/
        ├── app/ or pages/
        ├── components/
        └── package.json
```

---

## CRITICAL: Always use full venv paths on Windows

```bash
# Run Python
C:/Users/Arnav/Desktop/atlas/src/backend/venv/Scripts/python.exe script.py

# Install packages
C:/Users/Arnav/Desktop/atlas/src/backend/venv/Scripts/pip.exe install package_name

# Start server
C:/Users/Arnav/Desktop/atlas/src/backend/venv/Scripts/python.exe -m uvicorn main:app --reload --port 8000
```

Never use plain `python` or `pip` — they point to the wrong environment.

---

## API Endpoints (all built and tested)

| Method | Route | Purpose | Status |
|---|---|---|---|
| GET | / | Health check | ✅ |
| POST | /compare | Upload 2 images + mode → score JSON | ✅ |
| POST | /memory/create | Register asset profile + store embedding | ✅ |
| GET | /memory/{name} | Retrieve asset profile metadata | ✅ |
| POST | /memory/compare | Upload new image + profile name → score | ✅ |

---

## Consistency Scoring Logic (scorer.py)

4 modes — weights change based on asset type:

| Mode | Face | Style | Color | Use for |
|---|---|---|---|---|
| character | 0.5 | 0.3 | 0.2 | People, characters |
| environment | 0.0 | 0.5 | 0.5 | Backgrounds, locations |
| prop | 0.0 | 0.4 | 0.6 | Objects, products |
| style | 0.0 | 0.8 | 0.2 | Art style across a series |

When face weight = 0, face scoring is skipped entirely (no wasted inference).

```
Input: reference_image, new_image, mode (default: "character")

Step 1: Face embedding → DeepFace FaceNet → cosine similarity → face_score
Step 2: Style embedding → CLIP ViT-B/32 → cosine similarity → style_score  
Step 3: Color histogram → OpenCV HSV → cv2.compareHist → color_score

Final: weighted sum based on mode weights
Output: { face_score, style_score, color_score, final_score, pass, mode, threshold, warnings[] }
```

Pass threshold: 0.70 (needs calibration — known issue, see DECISIONS.md)

---

## Memory Engine Logic (memory.py)

```
create_profile(name, image_path, mode, metadata)
  → extracts 512-dim CLIP embedding
  → upserts into ChromaDB with name as ID
  → copies image to profiles/<name>.jpg
  → writes metadata to profiles.json

get_profile(name)
  → reads profiles.json
  → confirms embedding exists in ChromaDB
  → returns metadata + embedding_dim

compare_against_profile(name, new_image_path)
  → loads stored reference image path from profile
  → calls consistency_score(reference_path, new_image_path, mode)
  → returns full score JSON
```

---

## Known Issues / Technical Debt

- Threshold 0.70 is uncalibrated — same person in different lighting can fail
- Color score is sensitive to lighting changes (expected, but needs mode-specific tuning)
- Windows cp1252 emoji crash — fixed with ASCII encoding in warning handler
- Server must be restarted manually after code changes (no --reload used currently)
- Supabase not yet integrated — using local JSON registry + ChromaDB for now
- No score history stored yet — each comparison is stateless

---

## Roadmap

```
Week 1 ✅  Scoring engine (scorer.py — 3 models, 4 modes)
Week 2 ✅  FastAPI REST API (main.py — 5 endpoints)
Week 3 ✅  Memory engine (memory.py — ChromaDB profiles)
Week 4 ✅  Next.js frontend (compare UI, live at localhost:3000)
Week 5 ⬜  Deploy (Railway + Vercel) + README + demo GIF
Week 6 ⬜  Score history (Supabase — store results over time)
Week 6 ⬜  Drift dashboard (track asset score across generations)
Week 7 ⬜  Threshold calibration (mode-specific, data-driven)
Week 7 ⬜  Actionable failure reports (tell artist what to fix)
Phase 3    Replicate API + IP-Adapter integration (auto-retry loop)
```

---

## What Atlas is NOT (scope guard)

- Not an image generator
- Not a video editor
- Not a prompt tool
- Does not auto-fix low-scoring images (detection, not correction — Phase 3)
- No Midjourney integration (closed API — use Replicate/SD instead)
