# SmartSwing — AI-Powered Golf Swing Analysis System

## Overview

SmartSwing is a mobile-first, computer-vision-based golf swing analysis platform that enables recreational and amateur golfers to diagnose swing mechanics in real-time using only a smartphone camera.

### Key Features

1. **Swing Detection** — Automatically identifies the start and end of swing from video.
2. **Biomechanical Analysis** — Extracts keypoints (shoulders, hips, arms, club) using pose estimation.
3. **Performance Scoring** — Generates a 0–100 Swing Accuracy Score based on plane consistency and alignment.
4. **Visual Feedback** — Overlays swing plane lines and corrective guidance on video.
5. **Progress Tracking** — Stores sessions, visualizes historical scores, identifies trends.

## Architecture

### Tech Stack

- **Frontend**: React (web) / React Native (mobile), TailwindCSS
- **Backend**: Flask / FastAPI (Python), OpenCV, MediaPipe
- **Database**: SQLite (local) / PostgreSQL (cloud)
- **Pose Estimation**: MediaPipe Pose
- **Video Processing**: OpenCV
- **Deployment**: Docker, cloud (AWS/GCP optional)

### System Components

```
SmartSwing/
├── backend/
│   ├── swing_detection.py          # Video analysis, swing start/end detection
│   ├── pose_estimation.py          # MediaPipe keypoint extraction
│   ├── biomechanics.py             # Swing plane, club path, rotation calculations
│   ├── scoring.py                  # Swing Accuracy Score algorithm
│   ├── visual_feedback.py          # Overlay generation
│   ├── database.py                 # Session storage and retrieval
│   ├── app.py                      # Flask/FastAPI server
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── VideoUpload.jsx
│   │   │   ├── SwingAnalysis.jsx
│   │   │   ├── ProgressDashboard.jsx
│   │   │   └── FeedbackOverlay.jsx
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Analysis.jsx
│   │   │   └── History.jsx
│   │   └── App.jsx
│   └── package.json
├── config.py                       # Configuration and constants
├── docker-compose.yml
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.8+
- Node.js 16+
- pip and npm

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

## Usage

1. **Upload or Record Video**: Use smartphone camera to record a golf swing (5–10 seconds).
2. **Automatic Analysis**: System detects swing, extracts keypoints, and computes metrics.
3. **View Results**: See Swing Accuracy Score, visual feedback, and error breakdown.
4. **Track Progress**: Historical sessions viewable in timeline dashboard.

## API Endpoints

- `POST /analyze` — Submit video for analysis.
- `GET /sessions/<session_id>` — Retrieve analysis results.
- `GET /history` — Fetch all user sessions.
- `GET /metrics/<session_id>` — Detailed biomechanical metrics.

## Scoring Logic

**Swing Accuracy Score (0–100)** computed from:
- Backswing plane consistency (±10° tolerance): 30 points
- Downswing alignment (face angle vs. plane): 30 points
- Rotational stability (shoulder–hip separation): 20 points
- Impact position and follow-through: 20 points

## Known Limitations

- Pose estimation accuracy depends on video quality and lighting.
- Single-camera angle (frontal view optimal).
- No club-head speed or distance estimation (future feature).

## Future Enhancements

- Multi-angle analysis (side/face-on views).
- Integration with wearable IMUs for absolute angle measurement.
- AI coach chatbot for personalized tips.
- Multiplayer comparison and leaderboards.
- Integration with golf handicap tracking systems.

## License

MIT License — See LICENSE file.

## Support

For issues or feature requests, open a GitHub issue or contact support@smartswing.app
