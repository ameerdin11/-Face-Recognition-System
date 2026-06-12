"""
Face Recognition System
========================
Identifies known people from a database using image files.

Requirements:
    pip install face-recognition opencv-python numpy Pillow

Usage:
    1. Add known faces to the `known_faces/` folder
       - Name each image as: PersonName.jpg  (e.g., John_Doe.jpg)
    2. Put test images in `test_images/` folder
    3. Run: python face_recognition_system.py
"""

import os
import sys
import cv2
import numpy as np
import face_recognition
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont




# ──────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────
KNOWN_FACES_DIR = "known_faces"       # Folder with labeled face images
TEST_IMAGES_DIR = "test_images"       # Folder with images to identify
OUTPUT_DIR      = "output"            # Folder to save results
TOLERANCE       = 0.55               # Lower = stricter matching (0.4–0.6 recommended)
MODEL           = "hog"              # "hog" (faster) or "cnn" (more accurate, needs GPU)

# Colors for bounding boxes (BGR for OpenCV)
COLOR_KNOWN   = (0, 200, 0)          # Green  — recognized person
COLOR_UNKNOWN = (0, 0, 220)          # Red    — unknown face


# ──────────────────────────────────────────────
# STEP 1: Load the known faces database
# ──────────────────────────────────────────────
def load_known_faces(known_faces_dir: str) -> tuple[list, list]:
    """
    Reads all images from known_faces_dir and encodes their faces.
    Filename (without extension) becomes the person's name.
    Supports: .jpg, .jpeg, .png, .bmp, .webp
    """
    known_encodings = []
    known_names     = []

    supported = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    path = Path(known_faces_dir)

    if not path.exists():
        print(f"[ERROR] Known faces folder not found: {known_faces_dir}")
        return [], []

    images = [f for f in path.iterdir() if f.suffix.lower() in supported]
    if not images:
        print(f"[WARNING] No images found in '{known_faces_dir}'")
        return [], []

    print(f"\n📂 Loading known faces from '{known_faces_dir}' ...")
    for img_path in sorted(images):
        name = img_path.stem.replace("_", " ")   # John_Doe → John Doe
        image = face_recognition.load_image_file(str(img_path))
        encodings = face_recognition.face_encodings(image)

        if len(encodings) == 0:
            print(f"   ⚠️  No face found in {img_path.name} — skipping")
            continue
        if len(encodings) > 1:
            print(f"   ⚠️  Multiple faces in {img_path.name} — using first one")

        known_encodings.append(encodings[0])
        known_names.append(name)
        print(f"   ✅ Loaded: {name}")

    print(f"\n✅ Database ready — {len(known_names)} person(s) loaded.\n")
    return known_encodings, known_names


# ──────────────────────────────────────────────
# STEP 2: Recognize faces in a single image
# ──────────────────────────────────────────────
def recognize_faces_in_image(
    image_path: str,
    known_encodings: list,
    known_names: list,
    tolerance: float = TOLERANCE,
    model: str = MODEL,
) -> dict:
    """
    Detects and identifies all faces in image_path.

    Returns a dict with:
        - image_path: original path
        - results: list of {name, confidence, location}
        - annotated_image: numpy array with drawn boxes/labels
    """
    image = face_recognition.load_image_file(image_path)
    rgb   = image                         # face_recognition expects RGB
    bgr   = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)   # OpenCV expects BGR

    # Detect face locations and compute encodings
    locations  = face_recognition.face_locations(rgb, model=model)
    encodings  = face_recognition.face_encodings(rgb, locations)

    results = []

    for encoding, location in zip(encodings, locations):
        top, right, bottom, left = location

        if known_encodings:
            distances = face_recognition.face_distance(known_encodings, encoding)
            best_idx  = int(np.argmin(distances))
            best_dist = distances[best_idx]
            confidence = round((1 - best_dist) * 100, 1)   # Convert to %

            if best_dist <= tolerance:
                name  = known_names[best_idx]
                color = COLOR_KNOWN
                label = f"{name} ({confidence}%)"
            else:
                name  = "Unknown"
                color = COLOR_UNKNOWN
                label = "Unknown"
        else:
            name  = "Unknown"
            color = COLOR_UNKNOWN
            label = "Unknown"
            confidence = 0.0

        results.append({
            "name":       name,
            "confidence": confidence,
            "location":   location,
        })

        # Draw bounding box
        cv2.rectangle(bgr, (left, top), (right, bottom), color, 2)

        # Draw label background
        text_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        cv2.rectangle(
            bgr,
            (left, bottom),
            (left + text_size[0] + 6, bottom + text_size[1] + 10),
            color, cv2.FILLED
        )
        # Draw label text
        cv2.putText(
            bgr, label,
            (left + 3, bottom + text_size[1] + 5),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6,
            (255, 255, 255), 1
        )

    return {
        "image_path":       image_path,
        "results":          results,
        "annotated_image":  bgr,
        "total_faces":      len(results),
    }


# ──────────────────────────────────────────────
# STEP 3: Process all test images
# ──────────────────────────────────────────────
def process_all_images(
    test_dir: str,
    output_dir: str,
    known_encodings: list,
    known_names: list,
) -> list[dict]:
    """
    Runs recognition on every image in test_dir and saves annotated copies
    to output_dir.
    """
    supported = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    test_path = Path(test_dir)
    out_path  = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    images = [f for f in test_path.iterdir() if f.suffix.lower() in supported]
    if not images:
        print(f"[WARNING] No test images found in '{test_dir}'")
        return []

    print(f"🔍 Processing {len(images)} image(s) from '{test_dir}' ...\n")
    all_results = []

    for img_path in sorted(images):
        print(f"  🖼️  {img_path.name}")
        result = recognize_faces_in_image(
            str(img_path), known_encodings, known_names
        )

        # Save annotated image
        out_file = out_path / f"result_{img_path.name}"
        cv2.imwrite(str(out_file), result["annotated_image"])

        # Print per-image summary
        if result["total_faces"] == 0:
            print(f"       No faces detected.")
        else:
            for r in result["results"]:
                icon = "✅" if r["name"] != "Unknown" else "❓"
                conf = f"  ({r['confidence']}% confidence)" if r["name"] != "Unknown" else ""
                print(f"       {icon} {r['name']}{conf}")

        print(f"       💾 Saved → {out_file}\n")
        all_results.append(result)

    return all_results


# ──────────────────────────────────────────────
# STEP 4: Print summary report
# ──────────────────────────────────────────────
def print_summary(all_results: list[dict]):
    print("=" * 50)
    print("         RECOGNITION SUMMARY")
    print("=" * 50)

    total_faces     = sum(r["total_faces"] for r in all_results)
    total_known     = sum(
        1 for r in all_results
        for face in r["results"] if face["name"] != "Unknown"
    )
    total_unknown   = total_faces - total_known

    print(f"  Images processed : {len(all_results)}")
    print(f"  Faces detected   : {total_faces}")
    print(f"  Recognized       : {total_known}")
    print(f"  Unknown          : {total_unknown}")
    print("=" * 50)

    # Per-person count
    from collections import Counter
    names = [
        face["name"]
        for r in all_results
        for face in r["results"]
        if face["name"] != "Unknown"
    ]
    if names:
        print("\n  Appearances per person:")
        for name, count in Counter(names).most_common():
            print(f"    • {name}: {count}x")

    print(f"\n  Annotated images saved to: ./{OUTPUT_DIR}/")
    print("=" * 50)


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def main():
    if sys.platform.startswith('win'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')

    print("╔══════════════════════════════════════╗")
    print("║     Face Recognition System          ║")
    print("╚══════════════════════════════════════╝")

    # 1. Load database
    known_encodings, known_names = load_known_faces(KNOWN_FACES_DIR)

    # 2. Process test images
    all_results = process_all_images(
        TEST_IMAGES_DIR, OUTPUT_DIR, known_encodings, known_names
    )

    # 3. Summary
    if all_results:
        print_summary(all_results)
    else:
        print("\n⚠️  No images were processed. Add images to the 'test_images/' folder.")


if __name__ == "__main__":
    main()
