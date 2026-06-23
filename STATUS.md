# Atlas — STATUS.md
> Update this file at the END of every Claude Code session. This is your memory across sessions.

---

## Current Week: Week 5
## Current Focus: Deploy to Railway + Vercel

---

## Week 1 ✅ — Scoring Engine
- [x] Install dependencies: deepface, clip, opencv-python, torch, numpy, tf-keras
- [x] Write scorer.py — face embeddings (DeepFace FaceNet)
- [x] Write scorer.py — style embeddings (CLIP ViT-B/32)
- [x] Write scorer.py — color histogram (OpenCV HSV)
- [x] Add 4 modes: character / environment / prop / style with correct weights
- [x] Combine into weighted final score with threshold
- [x] Test with 2 real face images from command line
- [x] Handle edge case: no face detected → face_score=0.0 + warning
- [x] Handle edge case: corrupted image → clear error message
- [x] Fix Windows cp1252 emoji crash in warning handler

**Result:** `python scorer.py img1.jpg img2.jpg` → full JSON score output

---

## Week 2 ✅ — FastAPI REST API
- [x] Set up FastAPI project in main.py
- [x] POST /compare — accepts 2 images + mode, returns score JSON
- [x] GET / — health check
- [x] Input validation: file type (JPEG/PNG/WebP), file size (10MB limit)
- [x] Error handling: corrupt image → 422, wrong type → 415, no face → 200 + warning
- [x] Tested all endpoints via curl
- [x] CORS enabled for port 3000 (frontend)

**Result:** API live at localhost:8000, all 3 curl tests pass

---

## Week 3 ✅ — Memory Engine
- [x] Create memory.py with ChromaDB integration
- [x] create_profile() — extract CLIP embedding, store in ChromaDB, save to profiles.json
- [x] get_profile() — retrieve metadata + confirm embedding exists
- [x] compare_against_profile() — load stored reference, run full consistency_score()
- [x] POST /memory/create endpoint
- [x] GET /memory/{name} endpoint (404 if not found)
- [x] POST /memory/compare endpoint
- [x] Tested: "Detective Maya" profile created, same image → 1.0000, different person → 0.3995

**Result:** Asset memory working. Upload once, compare forever.

---

## Week 4 ✅ — Next.js Frontend
- [x] Next.js app created in src/frontend/ with Tailwind CSS
- [x] Compare page at /compare
- [x] Two drag-and-drop upload boxes with live preview
- [x] Mode selector: character / environment / prop / style
- [x] "Check Consistency" button (disabled until both images loaded)
- [x] Spinner during API call
- [x] Result card: final score as large %, PASS/FAIL badge, 3 animated bar charts
- [x] Warning box for face detection failures
- [x] Dark theme UI

**Result:** Full browser flow working. Tested with real Scarlett Johansson photos:
- Same person different photos: 80% PASS ✅
- Different person: 61% FAIL ✅ (correct behaviour)

---

## Week 5 ⬜ — Deploy + Portfolio

### Session 1 (Do this first tomorrow)
- [ ] Deploy FastAPI backend to Railway
- [ ] Set environment variables on Railway
- [ ] Update frontend API URL from localhost:8000 to Railway URL
- [ ] Deploy frontend to Vercel
- [ ] Test full flow on production URLs

### Session 2
- [ ] Record demo GIF (2 image uploads → score result)
- [ ] Write README.md with live URL, demo GIF, architecture diagram
- [ ] Add project to arnavambre.com portfolio

### Session 3
- [ ] Draft LinkedIn post with screenshot
- [ ] Write resume bullet points

**End of week deliverable:** Live URL + demo GIF + LinkedIn post

---

## Week 6 ⬜ — Score History + Drift Dashboard
- [ ] Set up Supabase project + PostgreSQL schema
- [ ] Store every comparison result: asset_name, score, mode, timestamp
- [ ] New endpoint: GET /history/{name} → all scores for that asset over time
- [ ] Drift dashboard page in frontend: line chart of score over generations
- [ ] Alert when score drops more than 10% between generations

**End of week deliverable:** Can see Detective Maya's score across 10 generations as a chart

---

## Week 7 ⬜ — Calibration + Actionable Reports
- [ ] Calibrate thresholds per mode using real test image pairs
- [ ] Actionable failure report: "Face drifted — regenerate with stronger reference"
- [ ] Add Claude API call to generate human-readable explanation of failure
- [ ] Mode-specific threshold: character=0.70, environment=0.65, prop=0.75, style=0.80

---

## Session Log

| Date | Session # | What was done | What broke / needs fixing |
|---|---|---|---|
| 2026-06-22 | 1 | Installed all deps into venv; fixed deepface/CLIP installs | Had to use full venv path — plain pip installs to wrong env |
| 2026-06-22 | 2 | Built get_face_score() with DeepFace FaceNet; fixed enforce_detection; downloaded facenet_weights.h5 manually | Facenet weights must be pre-downloaded on Windows |
| 2026-06-22 | 3 | Built get_style_score() with CLIP ViT-B/32; 338MB weights auto-cached | Same cp1252 fix applied |
| 2026-06-22 | 4 | Built get_color_score() with OpenCV HSV histograms | color_score=0.0012 on different bg colors — correct |
| 2026-06-22 | 5 | Wired all 3 into consistency_score(); CLI works end-to-end; fixed box-drawing char crash | Tested on real face photos: face=0.29, style=0.76, color=0.15, final=0.40 FAIL |
| 2026-06-22 | 6 | Built FastAPI main.py: GET /, POST /compare, input validation, CORS | Server must be restarted manually (no --reload) |
| 2026-06-22 | 7 | Added error handling: corrupt→422, wrong type→415, no face→200+warning | All 3 curl tests pass |
| 2026-06-22 | 8 | Added 4 modes to scorer.py + mode param to POST /compare | All 4 modes tested: prop=0.82 PASS, style=0.99 PASS |
| 2026-06-22 | 9 (W3) | Built memory.py: create_profile, get_profile, compare_against_profile; ChromaDB + profiles.json | Same image→1.0000, different person→0.3995 |
| 2026-06-22 | 10 (W4) | Built Next.js frontend: drag-drop upload, mode selector, score card, bar charts | Tested: 80% PASS on same person, 61% FAIL on different person |

---

## Known Issues

| Issue | Severity | Fix |
|---|---|---|
| Threshold 0.70 uncalibrated | Medium | Week 7 — calibrate with real test pairs |
| Color score sensitive to lighting | Low | Expected — document as known behaviour |
| No score history stored | Medium | Week 6 — Supabase integration |
| Supabase not integrated | Low | Week 6 — JSON registry works for now |
| Server needs manual restart | Low | Add --reload flag when starting |

---

## Blockers
- None currently
