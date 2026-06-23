"""
Atlas — Memory Engine
memory.py

Stores asset profiles as CLIP embeddings in ChromaDB (local persistent).
A local JSON file (profiles.json) acts as a metadata registry.
Reference images are copied to src/backend/profiles/<name><ext> so that
compare_against_profile() can run the full three-scorer pipeline.

Public API:
    create_profile(name, image_path, mode, metadata) -> dict
    get_profile(name) -> dict
    compare_against_profile(name, new_image_path) -> dict
"""

import json
import os
import shutil
from datetime import datetime, timezone
from typing import Optional

import chromadb
import clip
import numpy as np
import torch
from PIL import Image

# ── Paths ──────────────────────────────────────────────────────────────────────
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DIR = os.path.join(BACKEND_DIR, "chroma_db")
PROFILES_DIR = os.path.join(BACKEND_DIR, "profiles")
REGISTRY_PATH = os.path.join(BACKEND_DIR, "profiles.json")

# ── ChromaDB (lazy-init so importing this module is cheap) ─────────────────────
_client: Optional[chromadb.PersistentClient] = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        os.makedirs(CHROMA_DIR, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = _client.get_or_create_collection(
            name="atlas_profiles",
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


# ── CLIP embedding ─────────────────────────────────────────────────────────────
_clip_model = None
_clip_preprocess = None


def _get_clip_embedding(image_path: str) -> list:
    """Extract normalised CLIP ViT-B/32 embedding. Returns a plain Python list."""
    global _clip_model, _clip_preprocess
    if _clip_model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _clip_model, _clip_preprocess = clip.load("ViT-B/32", device=device)

    device = next(_clip_model.parameters()).device
    image = _clip_preprocess(Image.open(image_path)).unsqueeze(0).to(device)
    with torch.no_grad():
        emb = _clip_model.encode_image(image)
    emb = emb / emb.norm(dim=-1, keepdim=True)
    return emb[0].cpu().tolist()


# ── Registry helpers ───────────────────────────────────────────────────────────
def _load_registry() -> dict:
    if not os.path.exists(REGISTRY_PATH):
        return {}
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_registry(registry: dict) -> None:
    with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)


# ── Public API ─────────────────────────────────────────────────────────────────
def create_profile(
    name: str,
    image_path: str,
    mode: str = "character",
    metadata: Optional[dict] = None,
) -> dict:
    """
    Extract CLIP embedding from image_path, store in ChromaDB.
    Copy reference image to profiles/<name><ext>.
    Save record to profiles.json.

    Upserts: calling again with the same name overwrites the existing profile.
    """
    os.makedirs(PROFILES_DIR, exist_ok=True)

    # Copy reference image so we can always re-run the full scoring pipeline
    ext = os.path.splitext(image_path)[1] or ".jpg"
    stored_image_path = os.path.join(PROFILES_DIR, f"{name}{ext}")
    shutil.copy2(image_path, stored_image_path)

    # Extract CLIP embedding
    embedding = _get_clip_embedding(image_path)

    # Build and persist metadata record
    record = {
        "name": name,
        "mode": mode,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image_path": stored_image_path,
        **(metadata or {}),
    }

    # Upsert into ChromaDB (replaces existing entry for this name)
    _get_collection().upsert(
        ids=[name],
        embeddings=[embedding],
        metadatas=[{"name": name, "mode": mode, "image_path": stored_image_path}],
    )

    # Persist to JSON registry
    registry = _load_registry()
    registry[name] = record
    _save_registry(registry)

    return {"created": True, "profile": record}


def get_profile(name: str) -> dict:
    """
    Retrieve metadata + embedding info for a stored profile.
    Raises KeyError if name does not exist.
    """
    registry = _load_registry()
    if name not in registry:
        raise KeyError(f"Profile '{name}' not found.")

    result = _get_collection().get(ids=[name], include=["embeddings", "metadatas"])
    if not result["ids"]:
        raise KeyError(
            f"Profile '{name}' exists in registry but its embedding is missing from ChromaDB. "
            "Re-create the profile to fix this."
        )

    return {
        "metadata": registry[name],
        "embedding_dim": len(result["embeddings"][0]),
    }


def compare_against_profile(name: str, new_image_path: str) -> dict:
    """
    Run consistency_score() comparing the stored reference image against new_image_path.
    Uses the mode saved when the profile was created.
    Returns the same JSON structure as POST /compare, plus a 'profile' key.
    """
    # Import here to avoid a circular import (scorer → memory is never needed)
    from scorer import consistency_score

    registry = _load_registry()
    if name not in registry:
        raise KeyError(f"Profile '{name}' not found.")

    profile = registry[name]
    stored_image_path = profile["image_path"]
    mode = profile.get("mode", "character")

    if not os.path.exists(stored_image_path):
        raise FileNotFoundError(
            f"Reference image for profile '{name}' not found at '{stored_image_path}'. "
            "The file may have been moved or deleted. Re-create the profile."
        )

    result = consistency_score(stored_image_path, new_image_path, mode=mode)
    result["profile"] = name
    return result
