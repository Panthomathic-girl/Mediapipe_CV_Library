# app/views.py
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import shutil
import os
import uuid
from .utils import count_pushups_in_video

router = APIRouter()

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/process")
async def count_pushups(video: UploadFile = File(...)):
    """
    Upload a video file and get the number of push-ups detected along with all detected poses.
    Best results: Side-view, good lighting, standard push-up form.
    """
    if not video.content_type or not video.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be a video")

    # Save video temporarily
    file_extension = video.filename.split(".")[-1] if "." in video.filename else "mp4"
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(video.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save video: {str(e)}")

    # Process video
    try:
        count, poses = count_pushups_in_video(file_path)
        return JSONResponse({
            "pushup_count": count,
            "poses": poses
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")
    finally:
        # Clean up temporary file
        if os.path.exists(file_path):
            os.remove(file_path)