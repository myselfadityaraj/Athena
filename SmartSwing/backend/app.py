"""
app.py — Flask API server for SmartSwing backend

Orchestrates swing analysis pipeline and exposes HTTP endpoints for video upload,
analysis, and result retrieval.
"""

import os
import uuid
from datetime import datetime
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import cv2

from swing_detection import SwingDetector, extract_swing_video
from pose_estimation import PoseEstimator
from biomechanics import BiomechanicsAnalyzer, detect_swing_errors
from scoring import SwingScorer
from visual_feedback import VisualFeedbackGenerator
from database import SwingDatabase


# Configuration
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Initialize Flask app
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Initialize services
db = SwingDatabase("smartswing.db")
scorer = SwingScorer()


def allowed_file(filename):
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route("/analyze", methods=["POST"])
def analyze_swing():
    """
    Analyze a golf swing video.
    
    Request:
        - video: video file (multipart/form-data)
        - user_id: user identifier (optional, defaults to "anonymous")
    
    Response:
        {
            "session_id": str,
            "overall_score": float (0-100),
            "score_category": str,
            "component_scores": {
                "plane_consistency": float,
                "path_quality": float,
                "rotation_separation": float,
                "rotation_sync": float,
                "impact_position": float
            },
            "recommendations": [str],
            "annotated_video_path": str,
            "swing_duration_sec": float
        }
    """
    try:
        # Validate request
        if "video" not in request.files:
            return jsonify({"error": "No video file provided"}), 400
        
        video_file = request.files["video"]
        if video_file.filename == "":
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(video_file.filename):
            return jsonify({"error": "Invalid file format. Allowed: mp4, avi, mov, mkv"}), 400
        
        user_id = request.form.get("user_id", "anonymous")
        session_id = str(uuid.uuid4())
        
        # Save uploaded video
        filename = secure_filename(f"{session_id}_{video_file.filename}")
        video_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        video_file.save(video_path)
        
        # Step 1: Detect swing
        swing_detector = SwingDetector()
        swing_bounds = swing_detector.analyze_video(video_path)
        
        if not swing_bounds or swing_bounds["duration_frames"] < 10:
            return jsonify({"error": "Could not detect swing in video"}), 400
        
        # Step 2: Extract swing portion
        swing_video_path = os.path.join(OUTPUT_FOLDER, f"{session_id}_swing.mp4")
        extract_swing_video(video_path, swing_video_path, swing_bounds["start_frame"], 
                           swing_bounds["end_frame"])
        
        swing_duration_sec = swing_bounds["duration_frames"] / 30.0  # Assuming 30 FPS
        
        # Step 3: Extract pose keypoints
        pose_estimator = PoseEstimator()
        keypoints_sequence = pose_estimator.extract_keypoints_sequence(swing_video_path)
        
        if not keypoints_sequence:
            return jsonify({"error": "Could not extract pose from swing"}), 400
        
        # Step 4: Compute biomechanics
        biomechanics_analyzer = BiomechanicsAnalyzer()
        metrics = biomechanics_analyzer.compute_all_metrics(keypoints_sequence)
        
        # Detect errors
        errors = detect_swing_errors(metrics)
        
        # Step 5: Compute score
        score_report = scorer.compute_overall_score(metrics)
        
        # Step 6: Generate visual feedback
        visual_feedback = VisualFeedbackGenerator()
        annotated_video_path = os.path.join(OUTPUT_FOLDER, f"{session_id}_annotated.mp4")
        
        visual_feedback.create_annotated_video(
            swing_video_path,
            annotated_video_path,
            keypoints_sequence,
            metrics,
            score_report,
            errors
        )
        
        # Step 7: Save to database
        analysis_data = {
            "timestamp": datetime.now().isoformat(),
            "video_filename": filename,
            "swing_duration_sec": swing_duration_sec,
            "swing_start_frame": swing_bounds["start_frame"],
            "swing_end_frame": swing_bounds["end_frame"],
            "score_report": score_report
        }
        
        db.save_session(session_id, user_id, analysis_data)
        
        # Return response
        return jsonify({
            "session_id": session_id,
            "user_id": user_id,
            "overall_score": score_report["overall_score"],
            "score_category": score_report["score_category"],
            "component_scores": score_report["component_scores"],
            "recommendations": score_report["recommendations"],
            "annotated_video_url": f"/output/{session_id}_annotated.mp4",
            "swing_duration_sec": swing_duration_sec,
            "errors": errors,
            "metrics": metrics
        }), 200
    
    except Exception as e:
        print(f"Error in /analyze: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/sessions/<session_id>", methods=["GET"])
def get_session(session_id):
    """Retrieve a stored analysis session."""
    try:
        session_data = db.get_session(session_id)
        
        if not session_data:
            return jsonify({"error": "Session not found"}), 404
        
        return jsonify(session_data), 200
    except Exception as e:
        print(f"Error in /sessions/<session_id>: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/history/<user_id>", methods=["GET"])
def get_history(user_id):
    """Retrieve analysis history for a user."""
    try:
        limit = request.args.get("limit", 50, type=int)
        sessions = db.get_user_history(user_id, limit=limit)
        
        return jsonify({
            "user_id": user_id,
            "session_count": len(sessions),
            "sessions": sessions
        }), 200
    except Exception as e:
        print(f"Error in /history/<user_id>: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/stats/<user_id>", methods=["GET"])
def get_stats(user_id):
    """Get aggregate statistics for a user."""
    try:
        stats = db.get_user_stats(user_id)
        
        return jsonify({
            "user_id": user_id,
            "stats": stats
        }), 200
    except Exception as e:
        print(f"Error in /stats/<user_id>: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/output/<filename>", methods=["GET"])
def serve_output(filename):
    """Serve output files (videos)."""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        if os.path.exists(file_path):
            return app.send_file(file_path, mimetype="video/mp4")
        else:
            return jsonify({"error": "File not found"}), 404
    except Exception as e:
        print(f"Error in /output/<filename>: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    return jsonify({"error": "File too large. Maximum size: 500 MB"}), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    print("Starting SmartSwing API server...")
    print("Available endpoints:")
    print("  POST   /analyze           — Analyze a golf swing video")
    print("  GET    /sessions/<id>     — Retrieve a stored session")
    print("  GET    /history/<user_id> — Get user's analysis history")
    print("  GET    /stats/<user_id>   — Get user statistics")
    print("  GET    /health            — Health check")
    print("\nServer running on http://localhost:5000")
    
    app.run(debug=True, host="0.0.0.0", port=5000)
