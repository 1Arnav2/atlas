# Atlas 🎬

> The operating system for AI-powered media production.

Atlas solves character consistency in AI-generated content. When studios use AI to generate characters across multiple scenes, faces drift, costumes change, styles shift. Atlas acts as memory + quality control — checking every new generation against the original reference.

---

## What it does

Upload two images of the same character. Atlas returns:

```json
{
  "face_score": 0.87,
  "style_score": 0.74,
  "color_score": 0.91,
  "final_score": 0.83,
  "pass": true
}
```

---

## Tech Stack

- **Backend:** FastAPI (Python)
- **Face scoring:** DeepFace
- **Style scoring:** CLIP (OpenAI)
- **Color scoring:** OpenCV
- **Database:** PostgreSQL via Supabase
- **Embeddings:** ChromaDB
- **Frontend:** Next.js + Tailwind

---

## Project Status

🟡 Week 1 in progress — building consistency scoring module

See [STATUS.md](./STATUS.md) for full progress.

---

## Running locally

```bash
# Backend
cd src/backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd src/frontend
npm install && npm run dev
```

---

## Built by

Arnav Ambre — NYU Tandon MOT '27
