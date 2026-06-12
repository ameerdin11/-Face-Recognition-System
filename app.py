import os
import sys
import base64
import cv2
import numpy as np
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# Import our helper functions
import face_recognition_system as fr

# Force UTF-8 encoding on Windows standard streams
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

app = FastAPI(title="Face Recognition API")

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables to store loaded faces database in memory
KNOWN_ENCODINGS = []
KNOWN_NAMES = []

def reload_database():
    global KNOWN_ENCODINGS, KNOWN_NAMES
    encodings, names = fr.load_known_faces(fr.KNOWN_FACES_DIR)
    KNOWN_ENCODINGS = encodings
    KNOWN_NAMES = names
    print(f"Database reloaded. Loaded {len(KNOWN_NAMES)} faces.")

# Initial load
reload_database()

# Endpoints
@app.get("/api/known_faces")
def get_known_faces():
    """
    Returns list of names and base64 URLs of their thumbnails from the known_faces directory.
    """
    supported = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    path = Path(fr.KNOWN_FACES_DIR)
    if not path.exists():
        return []
    
    faces = []
    for f in sorted(path.iterdir()):
        if f.suffix.lower() in supported:
            try:
                with open(f, "rb") as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                faces.append({
                    "name": f.stem.replace("_", " "),
                    "filename": f.name,
                    "image": f"data:image/{f.suffix[1:]};base64,{encoded_string}"
                })
            except Exception as e:
                print(f"Error loading {f.name}: {e}")
    return faces

@app.post("/api/upload_known")
async def upload_known(name: str = Form(...), file: UploadFile = File(...)):
    """
    Uploads a new face to the known_faces database and reloads the model.
    """
    if not name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    
    suffix = Path(file.filename).suffix
    if suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        raise HTTPException(status_code=400, detail="Unsupported image format")
        
    formatted_name = name.strip().replace(" ", "_")
    filename = f"{formatted_name}{suffix}"
    dest_path = Path(fr.KNOWN_FACES_DIR) / filename
    
    try:
        content = await file.read()
        
        # Verify that a face actually exists in this image before saving!
        import face_recognition
        nparr = np.frombuffer(content, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
            
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_img)
        if len(face_locations) == 0:
            raise HTTPException(status_code=400, detail="No face detected in the image. Please upload a clear portrait photo.")
            
        with open(dest_path, "wb") as f:
            f.write(content)
            
        # Reload database
        reload_database()
        return {"status": "success", "message": f"Successfully registered {name}"}
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save image: {str(e)}")

@app.post("/api/detect")
async def detect_faces(file: UploadFile = File(...)):
    """
    Uploads a test image, processes it, and returns the annotated image (base64) along with face metadata.
    """
    suffix = Path(file.filename).suffix
    if suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        raise HTTPException(status_code=400, detail="Unsupported image format")
        
    try:
        content = await file.read()
        
        # Save temp file
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        temp_file = temp_dir / file.filename
        with open(temp_file, "wb") as f:
            f.write(content)
            
        # Run recognition
        res = fr.recognize_faces_in_image(
            str(temp_file), KNOWN_ENCODINGS, KNOWN_NAMES, fr.TOLERANCE, fr.MODEL
        )
        
        # Clean up temp file
        if temp_file.exists():
            os.remove(temp_file)
            
        # Convert BGR annotated image to base64
        _, encoded_img = cv2.imencode(suffix, res["annotated_image"])
        base64_img = base64.b64encode(encoded_img).decode('utf-8')
        
        # Format face detections
        detections = []
        for face in res["results"]:
            top, right, bottom, left = face["location"]
            detections.append({
                "name": face["name"],
                "confidence": face["confidence"],
                "box": {"top": int(top), "right": int(right), "bottom": int(bottom), "left": int(left)}
            })
            
        return {
            "status": "success",
            "annotated_image": f"data:image/{suffix[1:]};base64,{base64_img}",
            "faces": detections,
            "total_faces": res["total_faces"]
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Recognition failed: {str(e)}")

# Create static directory if not exists
os.makedirs("static", exist_ok=True)

# Mount static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
