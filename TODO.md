# Atlas — TODO.md
> Current week tasks only. One session = one task.

---

## This Week: Week 5 — Deploy + Portfolio

---

### Session 1 — Deploy Backend to Railway
**Paste this to Claude Code:**
> "Read CONTEXT.md and STATUS.md. Week 5 Session 1: deploy the FastAPI backend to Railway. Create a railway.toml config file, a Procfile, and ensure requirements.txt is complete. Push to GitHub first if not already done. Deploy to Railway and give me the live backend URL. Use venv at C:/Users/Arnav/Desktop/atlas/src/backend/venv/Scripts/python.exe"

Done when: `https://your-app.railway.app/` returns `{"status": "ok", "service": "Atlas consistency scorer"}`

---

### Session 2 — Deploy Frontend to Vercel
**Paste this to Claude Code:**
> "Read CONTEXT.md and STATUS.md. Week 5 Session 2: update the frontend API URL from localhost:8000 to the Railway production URL [paste your Railway URL]. Then deploy the Next.js frontend to Vercel. Give me the live Vercel URL."

Done when: Full compare flow works on the Vercel URL with real images.

---

### Session 3 — README + Demo GIF
**Paste this to Claude Code:**
> "Read CONTEXT.md and STATUS.md. Week 5 Session 3: write a professional README.md for Atlas. Include: what it does, live demo URL, tech stack table, how to run locally, architecture diagram in ASCII, and API endpoint docs. Also write instructions for recording a demo GIF using ScreenToGif or Loom."

Done when: README looks portfolio-ready on GitHub.

---

### Session 4 — Portfolio + LinkedIn (do this in Claude chat, not Claude Code)
Come back to Claude chat and say:
> "Help me write the LinkedIn post, resume bullets, and portfolio case study for Atlas based on what was built."

---

## Week 6 Preview (don't start until Week 5 is fully done)

- Set up Supabase + store score history
- Build drift dashboard (line chart per asset)
- GET /history/{name} endpoint

## Week 7 Preview

- Calibrate thresholds with real test data
- Add Claude API call for actionable failure reports
