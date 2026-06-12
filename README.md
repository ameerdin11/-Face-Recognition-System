# 🔍 Face Recognition System

Identify known people from a database using image files.

---

## 📁 Project Structure

```
face_recognition_system/
│
├── face_recognition_system.py   ← Main script
├── requirements.txt
│
├── known_faces/                 ← Add labeled photos here
│   ├── John_Doe.jpg
│   ├── Jane_Smith.png
│   └── ...
│
├── test_images/                 ← Images to identify faces in
│   ├── group_photo.jpg
│   └── ...
│
└── output/                      ← Annotated results saved here (auto-created)
```

---

## ⚙️ Installation

### 1. Install system dependencies (Linux/macOS)
```bash
# Ubuntu / Debian
sudo apt-get install build-essential cmake libboost-all-dev

# macOS
brew install cmake boost
```

### 2. Install Python packages
```bash
pip install -r requirements.txt
```

> **Windows users:** Use WSL2 or install `dlib` via a pre-built wheel.  
> Download from: https://github.com/z-mahmud22/Dlib_Windows_Python3.x

---

## 🚀 Usage

### Step 1 — Add known faces
Place one clear photo per person in `known_faces/`.  
Name the file after the person (underscores become spaces):

```
known_faces/
├── Elon_Musk.jpg       →  "Elon Musk"
├── Marie_Curie.png     →  "Marie Curie"
└── Barack_Obama.jpg    →  "Barack Obama"
```

**Tips for best accuracy:**
- Use a clear, front-facing photo
- Good lighting, no sunglasses
- Only one face per image in `known_faces/`

### Step 2 — Add test images
Put any image(s) you want to scan in `test_images/`.

### Step 3 — Run
```bash
python face_recognition_system.py
```

### Step 4 — Check results
Annotated images are saved to `output/` with colored boxes:
- 🟢 **Green box** = recognized person with confidence %
- 🔴 **Red box** = unknown face

---

## ⚙️ Configuration

Edit these values at the top of `face_recognition_system.py`:

| Setting     | Default | Description |
|-------------|---------|-------------|
| `TOLERANCE` | `0.55`  | Match strictness. Lower = stricter. Range: 0.4–0.6 |
| `MODEL`     | `"hog"` | `"hog"` = fast (CPU), `"cnn"` = accurate (needs GPU) |

---

## 📊 Sample Output

```
╔══════════════════════════════════════╗
║     Face Recognition System         ║
╚══════════════════════════════════════╝

📂 Loading known faces from 'known_faces' ...
   ✅ Loaded: John Doe
   ✅ Loaded: Jane Smith

✅ Database ready — 2 person(s) loaded.

🔍 Processing 2 image(s) from 'test_images' ...

  🖼️  group_photo.jpg
       ✅ John Doe  (89.2% confidence)
       ❓ Unknown
       💾 Saved → output/result_group_photo.jpg

==================================================
         RECOGNITION SUMMARY
==================================================
  Images processed : 2
  Faces detected   : 3
  Recognized       : 2
  Unknown          : 1

  Appearances per person:
    • John Doe: 2x
    • Jane Smith: 1x
==================================================
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `dlib` install fails | Install cmake and build tools first |
| No face detected in known image | Use a clearer, front-facing photo |
| Wrong person identified | Lower `TOLERANCE` (e.g. `0.45`) |
| Too many "Unknown" | Raise `TOLERANCE` (e.g. `0.60`) |
| Slow processing | Switch `MODEL` to `"hog"` or resize large images |
