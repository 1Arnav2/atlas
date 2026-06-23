# Atlas — DECISIONS.md
> Log every non-obvious technical or product decision here. When Claude Code asks "why did we do X?", point here.

---

## Architecture Decisions

### ADR-001: Python backend over Node.js
**Decision:** FastAPI (Python)
**Why:** ML libraries (DeepFace, CLIP, OpenCV) are Python-native. Using Node would require a separate Python microservice anyway.
**Trade-off:** Slower cold start vs Node, but irrelevant at prototype stage.

---

### ADR-002: DeepFace over InsightFace for face embeddings
**Decision:** DeepFace (default model: VGG-Face or Facenet)
**Why:** Simpler API — `DeepFace.represent(img_path)` returns embedding with one line. InsightFace is more accurate but harder to set up.
**Revisit:** If face scoring accuracy is poor, switch to InsightFace in Week 3.

---

### ADR-003: CLIP for style similarity
**Decision:** OpenAI CLIP (ViT-B/32)
**Why:** CLIP embeddings capture semantic visual style, not just pixel similarity. Two images of the same character in different poses still score high.
**Trade-off:** Slower than pixel comparison but far more meaningful.

---

### ADR-004: Consistency score weights
**Decision:** face=0.5, style=0.3, color=0.2
**Why:** Character identity is primarily face. Style (clothing, art direction) is secondary. Color is a lightweight sanity check.
**Revisit:** Tune weights after testing on real generated image pairs.

---

### ADR-005: ChromaDB for embedding storage
**Decision:** ChromaDB
**Why:** Already used in SBI RAG Chatbot project. Familiar API. Local-first (no cloud dependency in development).
**Alternative:** pgvector (Postgres extension) — switch to this if we want everything in one DB.

---

### ADR-006: Supabase for PostgreSQL + file storage
**Decision:** Supabase
**Why:** Free tier. PostgreSQL + file storage + auth in one platform. Already familiar from LearnOS project.

---

### ADR-007: Pass threshold at 0.70
**Decision:** final_score > 0.70 = pass
**Why:** Arbitrary starting point. Needs calibration with real test data.
**Revisit:** After Week 1 testing — adjust based on what scores real consistent/inconsistent pairs produce.

---

## Product Decisions

### PDR-001: Face-only MVP, not video
**Decision:** Images only in prototype
**Why:** Video consistency is exponentially harder (frame-by-frame, temporal consistency). Images prove the concept first.

### PDR-002: No auth in prototype
**Decision:** No login/auth until Week 5 at earliest
**Why:** Adds complexity with no value at prototype stage. Single-user local testing is fine.

### PDR-003: Single character comparison, not batch
**Decision:** Compare one reference to one new image at a time
**Why:** Batch processing adds queuing complexity. Prove single comparison works first.
