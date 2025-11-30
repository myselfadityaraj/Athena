# SmartSwing - Complete Setup & Deployment Guide

## Project Overview

SmartSwing is a full-stack golf swing analysis system combining computer vision, biomechanical analysis, and machine learning to provide professional-grade swing feedback.

**Core Features:**
- Real-time swing detection and extraction
- Pose estimation using MediaPipe (13 keypoints)
- Biomechanical analysis (swing plane, club path, rotation stability)
- Swing accuracy scoring (0–100 scale with category classification)
- Visual feedback overlays (annotated videos)
- User session storage and progress tracking
- Web-based UI for video upload and result analysis

---

## Architecture

```
SmartSwing/
├── backend/
│   ├── swing_detection.py      # Motion-based swing detection
│   ├── pose_estimation.py      # MediaPipe pose extraction
│   ├── biomechanics.py         # Swing metrics computation
│   ├── scoring.py              # Swing accuracy scoring
│   ├── visual_feedback.py      # Video annotation & overlays
│   ├── database.py             # SQLite session storage
│   ├── app.py                  # Flask API server
│   ├── requirements.txt         # Python dependencies
│   ├── uploads/                # Input videos directory
│   └── outputs/                # Annotated videos directory
├── frontend/
│   ├── components/
│   │   ├── VideoUpload.jsx     # Video upload component
│   │   ├── VideoUpload.css
│   │   ├── SwingAnalysis.jsx   # Results display component
│   │   ├── SwingAnalysis.css
│   │   ├── ProgressDashboard.jsx  # User progress tracking
│   │   └── ProgressDashboard.css
│   ├── App.jsx                 # Main app component
│   ├── App.css
│   └── package.json            # React dependencies
├── docker-compose.yml          # Container orchestration
├── .env                        # Environment variables
└── README.md
```

---

## Installation & Setup

### 1. Prerequisites

- **Python 3.8+** with pip
- **Node.js 14+** and npm
- **Git**
- **Docker & Docker Compose** (optional, for containerized deployment)

### 2. Backend Setup

#### Step 1: Clone Repository
```bash
cd SmartSwing/backend
```

#### Step 2: Create Virtual Environment
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Dependencies:**
- opencv-python (4.8.1.78) — Video processing
- mediapipe (0.10.3) — Pose estimation
- numpy (1.24.3) — Numerical computation
- flask (3.0.0) — Web framework
- werkzeug (3.0.1) — WSGI utilities
- sqlalchemy (2.0.23) — ORM (optional)

#### Step 4: Verify Installation
```bash
python -c "import cv2, mediapipe, flask; print('All dependencies installed!')"
```

#### Step 5: Run Backend Server
```bash
python app.py
```

Server runs on **http://localhost:5000**

**Output:**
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

---

### 3. Frontend Setup

#### Step 1: Navigate to Frontend
```bash
cd ../frontend
```

#### Step 2: Create React App (if not already exists)
```bash
npx create-react-app . --template minimal
# or use Vite:
npm create vite@latest . -- --template react
```

#### Step 3: Install Dependencies
```bash
npm install
```

#### Step 4: Create `.env` File
```bash
# .env
REACT_APP_API_BASE_URL=http://localhost:5000
REACT_APP_API_TIMEOUT=300000
```

#### Step 5: Run Frontend Development Server
```bash
npm start
```

Frontend runs on **http://localhost:3000**

---

## API Endpoints

### 1. Analyze Swing (POST /analyze)

**Request:**
```bash
curl -X POST http://localhost:5000/analyze \
  -F "video=@swing.mp4" \
  -F "user_id=user123"
```

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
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
  "annotated_video_url": "/output/550e8400-e29b-41d4-a716-446655440000_annotated.mp4",
  "swing_duration_sec": 0.87,
  "errors": [
    "Jerky wrist path detected",
    "Poor hip-shoulder separation"
  ]
}
```

---

### 2. Get Session (GET /sessions/<session_id>)

```bash
curl http://localhost:5000/sessions/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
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

### 3. Get User History (GET /history/<user_id>)

```bash
curl "http://localhost:5000/history/user123?limit=10"
```

**Response:**
```json
{
  "user_id": "user123",
  "session_count": 5,
  "sessions": [
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440000",
      "timestamp": "2024-01-15T14:23:45.123456",
      "overall_score": 78.5,
      "score_category": "Good"
    },
    ...
  ]
}
```

---

### 4. Get User Statistics (GET /stats/<user_id>)

```bash
curl http://localhost:5000/stats/user123
```

**Response:**
```json
{
  "user_id": "user123",
  "stats": {
    "session_count": 5,
    "average_score": 72.3,
    "best_score": 85.6,
    "worst_score": 58.2
  }
}
```

---

## Scoring Algorithm

### Score Calculation

Each swing analysis produces a **0–100 score** based on weighted biomechanical components:

| Component | Weight | Description |
|-----------|--------|-------------|
| Plane Consistency | 30% | Shoulder line alignment stability |
| Path Quality | 25% | Wrist trajectory smoothness & efficiency |
| Rotation Separation | 20% | Hip-shoulder separation (power indicator) |
| Rotation Sync | 15% | Synchronization of hip & shoulder rotation |
| Impact Position | 10% | Wrist position at impact alignment |

**Formula:**
```
Overall Score = (0.30 × plane_consistency) + 
                (0.25 × path_quality) + 
                (0.20 × rotation_separation) + 
                (0.15 × rotation_sync) + 
                (0.10 × impact_position)
```

### Score Categories

| Score Range | Category | Recommendation |
|-------------|----------|-----------------|
| 85–100 | Excellent | Consistent swing; minor refinements only |
| 70–84 | Good | Solid fundamentals; focus on weak areas |
| 55–69 | Average | Multiple areas for improvement needed |
| 40–54 | Below Average | Significant coaching recommended |
| 0–39 | Needs Improvement | Fundamental swing corrections required |

---

## Usage Workflow

### 1. Record a Swing
- Film from front (90° to swing plane)
- Ensure good lighting
- Frame entire swing from address to finish
- Video format: MP4, AVI, MOV, or MKV (≤500 MB)

### 2. Upload to SmartSwing
1. Open http://localhost:3000
2. Click "Analyze" tab
3. Drag-drop video or click to select
4. Click "Analyze Swing"

### 3. Review Results
- **Overall Score** — 0–100 numerical rating
- **Component Breakdown** — Detailed scores for each aspect
- **Annotated Video** — Play video with overlays showing:
  - Shoulder line (blue) — swing plane reference
  - Wrist path (green-red gradient) — club path tracking
  - Score badge — large score display (top-right)
  - Error annotations — detected issues highlighted
  - Recommendation box — actionable feedback

### 4. Track Progress
- Click "Progress" tab to view:
  - Total swings analyzed
  - Average, best, and worst scores
  - Historical score timeline
  - Score distribution chart

---

## Customization

### Adjust Scoring Weights

Edit `backend/scoring.py`:

```python
class SwingScorer:
    WEIGHTS = {
        'plane_consistency': 0.30,    # Adjust these values
        'path_quality': 0.25,
        'rotation_separation': 0.20,
        'rotation_sync': 0.15,
        'impact_position': 0.10
    }
```

**Note:** Weights must sum to 1.0

### Change Video Settings

Edit `backend/app.py`:

```python
# Max file size (default: 500 MB)
MAX_FILE_SIZE = 500 * 1024 * 1024

# Allowed formats
ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}
```

### Customize UI Styling

Edit `frontend/components/*.css` files to change colors, fonts, layout.

---

## Docker Deployment (Optional)

### 1. Create `docker-compose.yml`

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    container_name: smartswing-backend
    ports:
      - "5000:5000"
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/outputs:/app/outputs
      - ./backend/smartswing.db:/app/smartswing.db
    environment:
      - FLASK_ENV=production
    command: python app.py

  frontend:
    build: ./frontend
    container_name: smartswing-frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_BASE_URL=http://localhost:5000
    depends_on:
      - backend
```

### 2. Build & Run
```bash
docker-compose up -d
```

### 3. Access Application
- Frontend: http://localhost:3000
- Backend: http://localhost:5000

---

## Troubleshooting

### Issue: MediaPipe not found
**Solution:**
```bash
pip install --upgrade mediapipe
```

### Issue: OpenCV video codec error
**Solution (macOS/Linux):**
```bash
brew install ffmpeg
pip install opencv-python
```

### Issue: Database locked error
**Solution:**
```bash
rm backend/smartswing.db
python backend/database.py  # Reinitialize
```

### Issue: CORS errors on frontend
**Solution:** Add CORS headers to `backend/app.py`:
```python
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
```

### Issue: Video upload fails (file too large)
**Solution:** Increase `MAX_FILE_SIZE` in `app.py` or compress video:
```bash
ffmpeg -i swing.mp4 -vf scale=1280:-1 -c:v libx264 -crf 23 swing_compressed.mp4
```

---

## Performance Optimization

### Backend
- **Enable video caching** for repeated uploads
- **Parallelize pose estimation** using multiprocessing
- **Reduce frame resolution** for faster processing (680x480)
- **Use GPU acceleration** (CUDA/OpenCL) if available

### Frontend
- **Lazy-load video components**
- **Compress images** in annotated videos
- **Implement progressive upload** for large files

---

## Known Limitations

1. **Single-camera analysis** — Frontal view required; no multi-angle support yet
2. **Lighting sensitivity** — Accuracy depends on video quality and lighting
3. **Occlusion** — Pose estimation fails if joints are hidden
4. **Club detection** — No explicit club-head speed measurement yet
5. **Real-time processing** — Analysis takes 5–15 seconds per swing

---

## Future Enhancements

- [ ] Multi-angle swing analysis (frontal + side views)
- [ ] Club-head speed and distance estimation
- [ ] AI-powered personalized coaching recommendations
- [ ] Mobile app (React Native)
- [ ] Real-time swing analysis (live camera feed)
- [ ] Comparison with pro golfer swings
- [ ] 3D swing reconstruction
- [ ] Integration with golf tracking sensors

---

## Support & Documentation

- **GitHub Issues:** Report bugs and request features
- **Documentation:** See README.md in each module
- **API Documentation:** Swagger UI at `/api/docs` (future)

---

## License

MIT License — See LICENSE file for details

---

**SmartSwing Development Team** — 2024
