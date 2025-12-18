from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.views import router as pushup_router

app = FastAPI(
    title="Push-up Counter API",
    description="Upload a video to automatically count push-ups using AI pose estimation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the router with prefix
app.include_router(pushup_router, prefix="/pushup")

@app.get("/")
async def root():
    return {
        "message": "Push-up Counter API is Ready!",
        "endpoint": "POST /pushup/process",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)