# SmartSwing - Professional Golf Swing Analysis System

**AI-powered golf swing analysis platform using computer vision, pose estimation, and advanced biomechanical metrics.**

![SmartSwing](https://img.shields.io/badge/Status-Production--Ready-brightgreen) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![React](https://img.shields.io/badge/React-18.2-61DAFB) ![License](https://img.shields.io/badge/License-MIT-green)

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [Scoring Algorithm](#scoring-algorithm)
- [Module Reference](#module-reference)
- [Usage Workflow](#usage-workflow)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Future Roadmap](#future-roadmap)

---

## ✨ Features

### Core Functionality

| Feature | Description |
|---------|-------------|
| **🎥 Swing Detection** | Automatic start/end frame detection using motion analysis |
| **📊 Pose Estimation** | 13-point skeletal tracking (shoulders, hips, elbows, wrists, ankles) |
| **💪 Biomechanics** | Swing plane, club path, rotation metrics, impact position |
| **📈 Swing Scoring** | 0–100 weighted algorithm with 5-tier categorization |
| **🎨 Visual Feedback** | Annotated videos with overlays, scores, errors, recommendations |
| **📱 Progress Tracking** | User session history, aggregate statistics, trend visualization |
| **🌐 Web UI** | React-based interface for upload, analysis, and review |
| **⚡ Fast Processing** | 5–15 second analysis time per swing |

---

## 🏗️ Architecture

### Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 18, Tailwind CSS, Axios |
| **Backend** | Python 3.8+, Flask 3.0, OpenCV 4.8 |
| **ML/CV** | MediaPipe Pose, NumPy |
| **Database** | SQLite 3 (local), PostgreSQL (optional) |
| **Deployment** | Docker, Docker Compose |

### Directory Structure

```
SmartSwing/
├── backend/
│   ├── swing_detection.py          # Motion-based swing detection (~160 lines)
│   ├── pose_estimation.py          # MediaPipe keypoint extraction (~190 lines)
│   ├── biomechanics.py             # Swing metrics computation (~260 lines)
│   ├── scoring.py                  # 0–100 scoring algorithm (~160 lines)
│   ├── visual_feedback.py          # Video annotation & overlays (~280 lines)
│   ├── database.py                 # SQLite session storage (~200 lines)
│   ├── app.py                      # Flask REST API server (~250 lines)
│   ├── requirements.txt            # Python dependencies
│   ├── uploads/                    # Input videos (auto-created)
│   ├── outputs/                    # Annotated videos (auto-created)
│   └── smartswing.db               # SQLite database (auto-created)
├── frontend/
│   ├── components/
│   │   ├── VideoUpload.jsx         # Drag-drop upload interface
│   │   ├── VideoUpload.css
│   │   ├── SwingAnalysis.jsx       # Results display
│   │   ├── SwingAnalysis.css
│   │   ├── ProgressDashboard.jsx   # User stats & history
│   │   └── ProgressDashboard.css
│   ├── App.jsx                     # Main app component
│   ├── App.css
│   ├── package.json
│   └── index.html
├── SETUP_GUIDE.md                  # Detailed installation guide
├── README.md                       # This file
└── docker-compose.yml              # Container orchestration
```

---

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.8+
python --version

# Node.js 14+
node --version
npm --version
```

### Installation (5 minutes)

#### Backend (Terminal 1)

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start Flask server
python app.py
```

**Expected Output:**
```
Starting SmartSwing API server...
Available endpoints:
  POST   /analyze           — Analyze a golf swing video
  GET    /sessions/<id>     — Retrieve a stored session
  GET    /history/<user_id> — Get user's analysis history
  GET    /stats/<user_id>   — Get user statistics
  GET    /health            — Health check

Server running on http://localhost:5000
```

#### Frontend (Terminal 2)

```bash
cd frontend

npm install
npm start
```

**Expected Output:**
```
Compiled successfully!
You can now view smartswing in the browser.
  Local:            http://localhost:3000
```

#### Access Application

Open browser to **http://localhost:3000**

---

## 📡 API Documentation

### 1. Analyze Swing Video

**Endpoint:** `POST /analyze`

**Request:**
```bash
curl -X POST http://localhost:5000/analyze \
  -F "video=@golf_swing.mp4" \
  -F "user_id=golfer_123"
```

**Response (200 OK):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "golfer_123",
  "overall_score": 78.5,
  "score_category": "Good",
  "component_scores": {
    "plane_consistency": 85.2,
    "path_quality": 72.3,
    "rotation_separation": 81.0,
    "rotation_sync": 75.5,
    "impact_position": 70.0
  },
  "recommendations": [
    "Improve wrist path smoothness - try slower backswing",
    "Strengthen hip-shoulder separation for more power",
    "Work on consistent swing plane - use alignment sticks"
  ],
  "annotated_video_url": "/output/550e8400_annotated.mp4",
  "swing_duration_sec": 0.87,
  "errors": [
    "Jerky wrist path detected",
    "Poor hip-shoulder separation"
  ]
}
```

---

### 2. Retrieve Session

**Endpoint:** `GET /sessions/<session_id>`

```bash
curl http://localhost:5000/sessions/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "golfer_123",
  "timestamp": "2024-01-15T14:23:45.123456",
  "swing_duration_sec": 0.87,
  "score": {
    "overall_score": 78.5,
    "score_category": "Good",
    "plane_consistency": 85.2,
    "path_quality": 72.3,
    "rotation_separation": 81.0,
    "rotation_sync": 75.5
  },
  "recommendations": [...]
}
```

---

### 3. Get User History

**Endpoint:** `GET /history/<user_id>`

```bash
curl "http://localhost:5000/history/golfer_123?limit=10"
```

**Response:**
```json
{
  "user_id": "golfer_123",
  "session_count": 5,
  "sessions": [
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440000",
      "timestamp": "2024-01-15T14:23:45",
      "overall_score": 78.5,
      "score_category": "Good"
    },
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440001",
      "timestamp": "2024-01-14T10:15:20",
      "overall_score": 71.3,
      "score_category": "Good"
    }
  ]
}
```

---

### 4. Get User Statistics

**Endpoint:** `GET /stats/<user_id>`

```bash
curl http://localhost:5000/stats/golfer_123
```

**Response:**
```json
{
  "user_id": "golfer_123",
  "stats": {
    "session_count": 5,
    "average_score": 72.3,
    "best_score": 85.6,
    "worst_score": 58.2
  }
}
```

---

### 5. Health Check

**Endpoint:** `GET /health`

```bash
curl http://localhost:5000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T14:23:45.123456"
}
```

---

## 📊 Scoring Algorithm

### Weighted Components

Each swing receives a **0–100 score** computed from 5 biomechanical components:

| Component | Weight | What It Measures | Range |
|-----------|--------|------------------|-------|
| **Plane Consistency** | 30% | Shoulder line alignment stability | 0–100 |
| **Path Quality** | 25% | Wrist trajectory smoothness & efficiency | 0–100 |
| **Rotation Separation** | 20% | Hip-shoulder separation (power indicator) | 0–100 |
| **Rotation Sync** | 15% | Synchronization of rotation movements | 0–100 |
| **Impact Position** | 10% | Wrist positioning at impact alignment | 0–100 |

**Total Weighting:** 100% (normalized)

### Score Formula

```
Overall Score = 
  (0.30 × plane_consistency) +
  (0.25 × path_quality) +
  (0.20 × rotation_separation) +
  (0.15 × rotation_sync) +
  (0.10 × impact_position)
```

### Score Tiers

| Score | Tier | Category | Feedback |
|-------|------|----------|----------|
| 85–100 | ⭐⭐⭐⭐⭐ | **Excellent** | Professional-level swing. Maintain form. |
| 70–84 | ⭐⭐⭐⭐ | **Good** | Solid fundamentals. Focus on weak components. |
| 55–69 | ⭐⭐⭐ | **Average** | Multiple improvements needed. Practice key areas. |
| 40–54 | ⭐⭐ | **Below Average** | Significant issues detected. Consider coaching. |
| 0–39 | ⭐ | **Needs Improvement** | Fundamental corrections required. Seek pro help. |

---

## 📚 Module Reference

### Backend Modules

#### 1. swing_detection.py (~160 lines)

**Purpose:** Detects swing start/end frames using motion analysis

```python
from swing_detection import SwingDetector, extract_swing_video

detector = SwingDetector()
swing_bounds = detector.analyze_video("video.mp4")

# Output:
# {
#   "start_frame": 12,
#   "end_frame": 45,
#   "duration_frames": 33,
#   "motion_scores": [...]
# }

# Extract swing portion
extract_swing_video("input.mp4", "output.mp4", 12, 45)
```

**Key Methods:**
- `analyze_video(video_path)` — Returns swing bounds
- `extract_swing_video()` — Saves swing-only clip

---

#### 2. pose_estimation.py (~190 lines)

**Purpose:** Extracts 13-point skeletal keypoints using MediaPipe

```python
from pose_estimation import PoseEstimator

estimator = PoseEstimator()

# Single frame
keypoints = estimator.extract_keypoints(frame)

# Video sequence
keypoints_sequence = estimator.extract_keypoints_sequence("video.mp4")

# Output: List of dicts with x, y, z, visibility per joint
```

**Key Points Tracked:**
- Shoulders (2), Hips (2), Elbows (2), Wrists (2), Ankles (2)
- Nose, Neck, Knees (2)

---

#### 3. biomechanics.py (~260 lines)

**Purpose:** Computes swing mechanics metrics

```python
from biomechanics import BiomechanicsAnalyzer, detect_swing_errors

analyzer = BiomechanicsAnalyzer()
metrics = analyzer.compute_all_metrics(keypoints_sequence)

# Output:
# {
#   "swing_plane": {"consistency": 85.2, "angle": 12.3},
#   "club_path": {"smoothness": 72.3, "efficiency": 78.5},
#   "rotation": {"separation": 81.0, "sync": 75.5},
#   "impact": {"position": 70.0}
# }

# Detect errors
errors = detect_swing_errors(metrics)
# Returns: ["Jerky wrist path", "Poor separation", ...]
```

---

#### 4. scoring.py (~160 lines)

**Purpose:** Generates swing accuracy score and recommendations

```python
from scoring import SwingScorer

scorer = SwingScorer()
report = scorer.compute_overall_score(metrics)

# Output:
# {
#   "overall_score": 78.5,
#   "score_category": "Good",
#   "component_scores": {
#     "plane_consistency": 85.2,
#     "path_quality": 72.3,
#     ...
#   },
#   "recommendations": ["Improve wrist smoothness", ...]
# }
```

---

#### 5. visual_feedback.py (~280 lines)

**Purpose:** Creates annotated videos with visual overlays

```python
from visual_feedback import VisualFeedbackGenerator

generator = VisualFeedbackGenerator()
generator.create_annotated_video(
    input_video="swing.mp4",
    output_video="annotated.mp4",
    keypoints_sequence=keypoints,
    metrics=metrics,
    score_report=report,
    errors=errors
)
```

**Overlays:**
- Shoulder line (blue reference)
- Wrist trajectory (green-to-red gradient)
- Score badge (color-coded by tier)
- Error annotations
- Recommendations box

---

#### 6. database.py (~200 lines)

**Purpose:** SQLite session storage and retrieval

```python
from database import SwingDatabase

db = SwingDatabase("smartswing.db")

# Save session
db.save_session(session_id, user_id, analysis_data)

# Retrieve session
session = db.get_session(session_id)

# Get user history
history = db.get_user_history(user_id, limit=10)

# Get user stats
stats = db.get_user_stats(user_id)
# Output: {"session_count": 5, "average_score": 72.3, ...}
```

---

#### 7. app.py (~250 lines)

**Purpose:** Flask REST API server orchestrating all modules

```python
from flask import Flask
from app import *

# Run server
# python app.py
# Server: http://localhost:5000

# Endpoints:
# POST   /analyze
# GET    /sessions/<id>
# GET    /history/<user_id>
# GET    /stats/<user_id>
# GET    /health
```

---

## 🎯 Usage Workflow

### Step 1: Record Your Swing

**Recording Guidelines:**
- **Angle:** Front view (90° to swing plane)
- **Framing:** Entire swing from address to finish
- **Distance:** 6–10 feet from camera
- **Lighting:** Outdoor or well-lit environment
- **Duration:** 5–10 seconds
- **Format:** MP4, AVI, MOV, or MKV

### Step 2: Upload to SmartSwing

1. Open **http://localhost:3000** in your browser
2. Click the **"Analyze"** tab
3. **Drag-and-drop** video or **click to browse**
4. Click **"Analyze Swing"** button
5. Wait 5–15 seconds for analysis

### Step 3: Review Results

The analysis displays:
- **Overall Score** (0–100 with color-coded tier)
- **Component Breakdown** (5 scores with progress bars)
- **Detected Errors** (common swing issues)
- **Personalized Recommendations** (actionable tips)
- **Annotated Video** (visual feedback overlay)

### Step 4: Track Progress

1. Click **"Progress"** tab to view:
   - Total swings analyzed
   - Average, best, worst scores
   - Historical score timeline
   - Score distribution chart

2. Use data to:
   - Identify weak areas
   - Monitor improvement trends
   - Set personal goals

---

## ⚙️ Configuration

### Adjust Scoring Weights

Edit `backend/scoring.py`:

```python
class SwingScorer:
    WEIGHTS = {
        'plane_consistency': 0.30,    # Adjust these
        'path_quality': 0.25,
        'rotation_separation': 0.20,
        'rotation_sync': 0.15,
        'impact_position': 0.10
    }
```

**Important:** Weights must sum to 1.0

---

### Video Upload Settings

Edit `backend/app.py`:

```python
# Max file size (default: 500 MB)
MAX_FILE_SIZE = 500 * 1024 * 1024

# Allowed formats
ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}
```

---

### Database Configuration

Edit `backend/database.py`:

```python
# Use custom database path
db = SwingDatabase(db_path="/custom/path/smartswing.db")
```

---

## 🐛 Troubleshooting

### Python: ModuleNotFoundError

**Error:** `ModuleNotFoundError: No module named 'mediapipe'`

**Solution:**
```bash
pip install --upgrade mediapipe opencv-python numpy
```

---

### Frontend: CORS Errors

**Error:** Browser console shows CORS errors from `/analyze` endpoint

**Solution:** Add CORS support to `backend/app.py`:

```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Add this line
```

---

### Database: Locked Error

**Error:** `sqlite3.OperationalError: database is locked`

**Solution:**
```bash
# Remove database and reinitialize
rm backend/smartswing.db

# Start server (will recreate database)
python backend/app.py
```

---

### Video: Codec Error

**Error:** OpenCV can't read video file

**Solution (Linux/macOS):**
```bash
brew install ffmpeg
pip install --upgrade opencv-python
```

**Solution (Windows):**
Download FFmpeg from https://ffmpeg.org/download.html

---

### Video: Upload Fails

**Error:** 413 Payload Too Large

**Solution:** Either:
1. Increase `MAX_FILE_SIZE` in `app.py`
2. Compress video before upload:
```bash
ffmpeg -i swing.mp4 -vf scale=1280:-1 -c:v libx264 -crf 23 swing_small.mp4
```

---

## 🐳 Docker Deployment

### Option 1: Docker Compose (Recommended)

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down

# Clean up (remove volumes)
docker-compose down -v
```

**Access:**
- Frontend: http://localhost:3000
- Backend: http://localhost:5000

---

### Option 2: Build Custom Image

```bash
# Build backend image
cd backend
docker build -t smartswing-backend .

# Run container
docker run -d -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/outputs:/app/outputs \
  smartswing-backend
```

---

## 📋 Requirements

### System Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM | 4 GB | 8 GB |
| Storage | 2 GB | 10 GB |
| CPU | 2 cores | 4 cores |
| GPU | None (optional) | CUDA-capable for faster processing |

### Python Dependencies

```
opencv-python==4.8.1.78
mediapipe==0.10.3
numpy==1.24.3
flask==3.0.0
werkzeug==3.0.1
sqlalchemy==2.0.23
```

### System Dependencies

- Python 3.8+
- Node.js 14+
- pip & npm package managers
- (Optional) FFmpeg for video processing
- (Optional) CUDA toolkit for GPU acceleration

---

## 🔮 Future Roadmap

### Phase 2 (Q1 2024)

- [ ] Multi-angle swing analysis (frontal + side views)
- [ ] Club-head speed and ball distance estimation
- [ ] Real-time live analysis (camera feed)

### Phase 3 (Q2 2024)

- [ ] AI-powered personalized coaching chatbot
- [ ] Mobile app (React Native)
- [ ] Swing comparison (before/after coaching)

### Phase 4 (Q3 2024)

- [ ] 3D swing reconstruction
- [ ] Integration with golf tracking sensors (Trackman, Foresight)
- [ ] Multiplayer comparison and leaderboards
- [ ] Voice feedback during analysis

### Long-term

- [ ] Wearable IMU integration
- [ ] Professional tour player swing database
- [ ] Golf handicap system integration
- [ ] Course management features

---

## 📖 Documentation

- **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** — Detailed setup, API reference, troubleshooting
- **Module Docstrings** — Inline documentation in each Python file
- **Component Comments** — JSX component documentation

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -m 'Add your feature'`
4. Push to branch: `git push origin feature/your-feature`
5. Submit Pull Request

---

## 📝 License

MIT License — See [LICENSE](./LICENSE) file

```
Copyright (c) 2024 SmartSwing

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

---

## 🙋 Support & Contact

For issues, questions, or feedback:
- Open a GitHub Issue
- Check [SETUP_GUIDE.md](./SETUP_GUIDE.md) for FAQs
- Review module docstrings for detailed API usage

---

## 🏌️ SmartSwing

**Elevate Your Golf Game with AI-Powered Analysis**

---

**Last Updated:** January 2024  
**Version:** 1.0.0  
**Status:** Production Ready ✅
