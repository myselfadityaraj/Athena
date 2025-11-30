"""
pose_estimation.py — Keypoint extraction using MediaPipe Pose

Extracts body keypoints (shoulders, hips, arms, hands) from video frames 
using MediaPipe Pose, optimized for golf swing analysis.
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Dict, Tuple, Optional


class PoseEstimator:
    """
    Extracts keypoints from video using MediaPipe Pose.
    """
    
    # MediaPipe Pose keypoint indices
    KEYPOINTS = {
        "nose": 0,
        "left_shoulder": 11,
        "right_shoulder": 12,
        "left_hip": 23,
        "right_hip": 24,
        "left_elbow": 13,
        "right_elbow": 14,
        "left_wrist": 15,
        "right_wrist": 16,
        "left_knee": 25,
        "right_knee": 26,
        "left_ankle": 27,
        "right_ankle": 28,
    }
    
    def __init__(self, static_image_mode: bool = False, smooth_landmarks: bool = True):
        """
        Args:
            static_image_mode: Use static image mode (slower but more accurate for single frames).
            smooth_landmarks: Apply temporal smoothing to keypoints.
        """
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=static_image_mode,
            model_complexity=1,  # 0=lite, 1=full
            smooth_landmarks=smooth_landmarks
        )
        self.mp_drawing = mp.solutions.drawing_utils
    
    def extract_keypoints(self, frame: np.ndarray) -> Optional[Dict]:
        """
        Extract keypoints from a single frame.
        
        Args:
            frame: Input image (BGR).
        
        Returns:
            Dictionary with keypoints or None if detection fails.
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        
        if not results.pose_landmarks:
            return None
        
        h, w, _ = frame.shape
        keypoints = {}
        
        for name, idx in self.KEYPOINTS.items():
            lm = results.pose_landmarks.landmark[idx]
            keypoints[name] = {
                "x": lm.x * w,
                "y": lm.y * h,
                "z": lm.z * w,  # Depth (relative)
                "visibility": lm.visibility
            }
        
        return keypoints
    
    def extract_keypoints_sequence(self, video_path: str, 
                                   frame_indices: Optional[List[int]] = None) -> List[Dict]:
        """
        Extract keypoints from a video sequence.
        
        Args:
            video_path: Path to video file.
            frame_indices: Optional list of specific frames to extract. If None, extracts all.
        
        Returns:
            List of keypoint dictionaries (one per frame).
        """
        cap = cv2.VideoCapture(video_path)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if frame_indices is None:
            frame_indices = list(range(frame_count))
        
        keypoints_sequence = []
        frame_idx = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_idx in frame_indices:
                keypoints = self.extract_keypoints(frame)
                if keypoints:
                    keypoints["frame_idx"] = frame_idx
                    keypoints_sequence.append(keypoints)
            
            frame_idx += 1
        
        cap.release()
        return keypoints_sequence
    
    def visualize_keypoints(self, frame: np.ndarray, keypoints: Dict) -> np.ndarray:
        """
        Draw keypoints and skeleton on frame.
        
        Args:
            frame: Input image.
            keypoints: Dictionary of keypoints.
        
        Returns:
            Image with drawn keypoints.
        """
        output = frame.copy()
        
        # Draw circles for keypoints
        for name, kp in keypoints.items():
            if "frame_idx" not in name:
                x, y = int(kp["x"]), int(kp["y"])
                cv2.circle(output, (x, y), 5, (0, 255, 0), -1)
                cv2.putText(output, name, (x + 5, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Draw skeleton connections
        connections = [
            ("left_shoulder", "right_shoulder"),
            ("left_shoulder", "left_elbow"),
            ("left_elbow", "left_wrist"),
            ("right_shoulder", "right_elbow"),
            ("right_elbow", "right_wrist"),
            ("left_shoulder", "left_hip"),
            ("right_shoulder", "right_hip"),
            ("left_hip", "right_hip"),
            ("left_hip", "left_knee"),
            ("right_hip", "right_knee"),
        ]
        
        for start, end in connections:
            if start in keypoints and end in keypoints:
                p1 = (int(keypoints[start]["x"]), int(keypoints[start]["y"]))
                p2 = (int(keypoints[end]["x"]), int(keypoints[end]["y"]))
                cv2.line(output, p1, p2, (0, 255, 0), 2)
        
        return output
    
    def close(self):
        """Release resources."""
        self.pose.close()


if __name__ == "__main__":
    # Example usage
    estimator = PoseEstimator()
    keypoints_seq = estimator.extract_keypoints_sequence("sample_swing.mp4")
    print(f"Extracted {len(keypoints_seq)} frames with keypoints")
    if keypoints_seq:
        print(f"Sample keypoints: {list(keypoints_seq[0].keys())}")
    estimator.close()
