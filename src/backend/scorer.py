"""
Atlas — Consistency Scoring Engine
scorer.py

Usage: python scorer.py <image_a> <image_b>
Output: JSON with face, style, color, and final consistency scores

Week 1 goal: get this running end-to-end from command line.
"""

import sys
import json
import numpy as np


# ── Face Score ─────────────────────────────────────────────────────────────────
def get_face_score(img_a: str, img_b: str) -> float:
    """
    Extract face embeddings from both images using DeepFace.
    Return cosine similarity (0-1). Returns 0.0 if no face detected.
    """
    try:
        from deepface import DeepFace

        emb_a = DeepFace.represent(img_path=img_a, model_name="Facenet", enforce_detection=False)
        emb_b = DeepFace.represent(img_path=img_b, model_name="Facenet", enforce_detection=False)

        vec_a = np.array(emb_a[0]["embedding"])
        vec_b = np.array(emb_b[0]["embedding"])

        # Cosine similarity
        score = np.dot(vec_a, vec_b) / (np.linalg.norm(vec_a) * np.linalg.norm(vec_b))
        return float(np.clip(score, 0.0, 1.0))

    except Exception as e:
        print(f"[WARNING] Face scoring failed: {str(e).encode('ascii', errors='replace').decode('ascii')}")
        return 0.0


# ── Style Score ────────────────────────────────────────────────────────────────
def get_style_score(img_a: str, img_b: str) -> float:
    """
    Extract CLIP embeddings from both images.
    Return cosine similarity (0-1).
    """
    try:
        import clip
        import torch
        from PIL import Image

        device = "cuda" if torch.cuda.is_available() else "cpu"
        model, preprocess = clip.load("ViT-B/32", device=device)

        image_a = preprocess(Image.open(img_a)).unsqueeze(0).to(device)
        image_b = preprocess(Image.open(img_b)).unsqueeze(0).to(device)

        with torch.no_grad():
            emb_a = model.encode_image(image_a)
            emb_b = model.encode_image(image_b)

        emb_a = emb_a / emb_a.norm(dim=-1, keepdim=True)
        emb_b = emb_b / emb_b.norm(dim=-1, keepdim=True)

        score = (emb_a @ emb_b.T).item()
        return float(np.clip(score, 0.0, 1.0))

    except Exception as e:
        print(f"[WARNING] Style scoring failed: {str(e).encode('ascii', errors='replace').decode('ascii')}")
        return 0.0


# ── Color Score ────────────────────────────────────────────────────────────────
def get_color_score(img_a: str, img_b: str) -> float:
    """
    Compare color histograms of both images using OpenCV.
    Return correlation score (0-1).
    """
    try:
        import cv2

        image_a = cv2.imread(img_a)
        image_b = cv2.imread(img_b)

        if image_a is None or image_b is None:
            print("[WARNING] Could not read one or both images for color scoring.")
            return 0.0

        # Convert to HSV for better color representation
        hsv_a = cv2.cvtColor(image_a, cv2.COLOR_BGR2HSV)
        hsv_b = cv2.cvtColor(image_b, cv2.COLOR_BGR2HSV)

        # Compute histograms
        hist_a = cv2.calcHist([hsv_a], [0, 1], None, [50, 60], [0, 180, 0, 256])
        hist_b = cv2.calcHist([hsv_b], [0, 1], None, [50, 60], [0, 180, 0, 256])

        cv2.normalize(hist_a, hist_a)
        cv2.normalize(hist_b, hist_b)

        score = cv2.compareHist(hist_a, hist_b, cv2.HISTCMP_CORREL)
        return float(np.clip(score, 0.0, 1.0))

    except Exception as e:
        print(f"[WARNING] Color scoring failed: {str(e).encode('ascii', errors='replace').decode('ascii')}")
        return 0.0


# ── Mode Weights ───────────────────────────────────────────────────────────────
MODES = {
    "character":   {"face": 0.5, "style": 0.3, "color": 0.2},  # people / characters
    "environment": {"face": 0.0, "style": 0.5, "color": 0.5},  # backgrounds / locations
    "prop":        {"face": 0.0, "style": 0.4, "color": 0.6},  # objects / products
    "style":       {"face": 0.0, "style": 0.8, "color": 0.2},  # art style across a series
}


# ── Final Score ────────────────────────────────────────────────────────────────
def consistency_score(img_a: str, img_b: str, mode: str = "character") -> dict:
    """
    Main function. Returns full consistency report.
    mode must be one of: character, environment, prop, style.
    """
    if mode not in MODES:
        raise ValueError(f"Unknown mode '{mode}'. Valid modes: {list(MODES.keys())}")

    weights = MODES[mode]
    PASS_THRESHOLD = 0.70

    print(f"Scoring: {img_a} vs {img_b} [mode={mode}]")
    print("Running face check...")
    face = get_face_score(img_a, img_b) if weights["face"] > 0 else 0.0

    print("Running style check...")
    style = get_style_score(img_a, img_b) if weights["style"] > 0 else 0.0

    print("Running color check...")
    color = get_color_score(img_a, img_b) if weights["color"] > 0 else 0.0

    final = (weights["face"] * face) + (weights["style"] * style) + (weights["color"] * color)

    return {
        "mode": mode,
        "face_score": round(face, 4),
        "style_score": round(style, 4),
        "color_score": round(color, 4),
        "final_score": round(final, 4),
        "pass": final >= PASS_THRESHOLD,
        "threshold": PASS_THRESHOLD,
    }


# ── CLI Entry Point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        print("Usage: python scorer.py <image_a> <image_b> [mode]")
        print(f"  mode: {list(MODES.keys())} (default: character)")
        sys.exit(1)

    img_a, img_b = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) == 4 else "character"
    result = consistency_score(img_a, img_b, mode=mode)
    print("\n--- Consistency Report ---")
    print(json.dumps(result, indent=2))
