"""
Atlas — FastAPI Entry Point
main.py

Run with:
    uvicorn main:app --reload --port 8000
"""

import os
import sys
import tempfile

import cv2
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

# Ensure scorer.py is importable when running from any working directory
sys.path.insert(0, os.path.dirname(__file__))
from memory import compare_against_profile, create_profile, get_profile
from scorer import MODES, consistency_score

app = FastAPI(title="Atlas", description="AI asset consistency checker", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_BYTES = 10 * 1024 * 1024  # 10 MB


def _assert_readable(path: str, field_name: str) -> None:
    """Raise HTTP 422 if the file at path cannot be decoded as an image."""
    try:
        with Image.open(path) as img:
            img.verify()          # catches truncated / corrupt headers
    except (UnidentifiedImageError, Exception):
        raise HTTPException(
            status_code=422,
            detail=f"{field_name} is corrupted or not a valid image file.",
        )

    if cv2.imread(path) is None:
        raise HTTPException(
            status_code=422,
            detail=f"{field_name} could not be decoded by OpenCV. File may be corrupted.",
        )


@app.get("/")
def health_check():
    return {"status": "ok", "service": "Atlas consistency scorer"}


@app.post("/compare")
async def compare(
    image_a: UploadFile = File(..., description="Reference image"),
    image_b: UploadFile = File(..., description="New image to compare"),
    mode: str = Form("character", description=f"Scoring mode: {list(MODES.keys())}"),
):
    # Validate mode
    if mode not in MODES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid mode '{mode}'. Valid modes: {list(MODES.keys())}",
        )

    # Validate content types
    for upload in (image_a, image_b):
        if upload.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=415,
                detail=f"Unsupported file type '{upload.content_type}'. Allowed: JPEG, PNG, WebP.",
            )

    # Read both files into memory and check sizes
    data_a = await image_a.read()
    data_b = await image_b.read()

    for name, data in (("image_a", data_a), ("image_b", data_b)):
        if len(data) > MAX_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"{name} exceeds 10 MB limit.",
            )

    # Write to temp files so scorer.py can read them with cv2 / DeepFace / CLIP
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as fa:
        fa.write(data_a)
        path_a = fa.name

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as fb:
        fb.write(data_b)
        path_b = fb.name

    try:
        # Validate both images are readable before running expensive models
        _assert_readable(path_a, "image_a")
        _assert_readable(path_b, "image_b")

        result = consistency_score(path_a, path_b, mode=mode)
    except HTTPException:
        raise  # re-raise validation errors as-is
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Scoring failed: {str(e).encode('ascii', errors='replace').decode('ascii')}",
        )
    finally:
        os.unlink(path_a)
        os.unlink(path_b)

    # If mode uses face scoring but face_score came back 0.0, detection likely failed
    warnings = []
    if MODES[mode]["face"] > 0 and result.get("face_score", 0.0) == 0.0:
        warnings.append(
            "Face detection failed or no face found in one or both images. "
            "face_score has been set to 0.0 and may not reflect true facial similarity."
        )
    if warnings:
        result["warnings"] = warnings

    return JSONResponse(content=result)


# ── Memory endpoints ────────────────────────────────────────────────────────────

@app.post("/memory/create")
async def memory_create(
    image: UploadFile = File(..., description="Reference image for this profile"),
    name: str = Form(..., description="Unique profile name (e.g. 'Detective Maya')"),
    mode: str = Form("character", description=f"Scoring mode: {list(MODES.keys())}"),
):
    if mode not in MODES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid mode '{mode}'. Valid modes: {list(MODES.keys())}",
        )
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{image.content_type}'. Allowed: JPEG, PNG, WebP.",
        )

    data = await image.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="image exceeds 10 MB limit.")

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        tmp.write(data)
        tmp_path = tmp.name

    try:
        _assert_readable(tmp_path, "image")
        result = create_profile(name=name, image_path=tmp_path, mode=mode)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Profile creation failed: {str(e).encode('ascii', errors='replace').decode('ascii')}",
        )
    finally:
        os.unlink(tmp_path)

    return JSONResponse(content=result)


@app.get("/memory/{name}")
def memory_get(name: str):
    try:
        result = get_profile(name)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return JSONResponse(content=result)


@app.post("/memory/compare")
async def memory_compare(
    image: UploadFile = File(..., description="New image to compare against stored profile"),
    name: str = Form(..., description="Profile name to compare against"),
):
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{image.content_type}'. Allowed: JPEG, PNG, WebP.",
        )

    data = await image.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="image exceeds 10 MB limit.")

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        tmp.write(data)
        tmp_path = tmp.name

    try:
        _assert_readable(tmp_path, "image")
        result = compare_against_profile(name=name, new_image_path=tmp_path)
    except HTTPException:
        raise
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e).encode('ascii', errors='replace').decode('ascii'),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Comparison failed: {str(e).encode('ascii', errors='replace').decode('ascii')}",
        )
    finally:
        os.unlink(tmp_path)

    # Same face-detection warning logic as /compare
    mode = result.get("mode", "character")
    if MODES.get(mode, {}).get("face", 0) > 0 and result.get("face_score", 0.0) == 0.0:
        result.setdefault("warnings", []).append(
            "Face detection failed or no face found. face_score set to 0.0."
        )

    return JSONResponse(content=result)
