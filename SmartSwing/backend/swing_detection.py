"""
swing_detection.py — Video analysis and swing start/end detection

This module processes video input, detects motion, and identifies the start and end frames 
of a golf swing using motion magnitude analysis and frame differencing.
"""

import cv2
import numpy as np
from typing import Tuple, Dict


class SwingDetector:
    """
    Detects the start and end frames of a golf swing from video.
    """
    
    def __init__(self, motion_threshold: float = 500, smooth_window: int = 5):
        """
        Args:
            motion_threshold: Pixel-wise motion magnitude threshold to detect movement.
            smooth_window: Frames for smoothing motion signal.
        """
        self.motion_threshold = motion_threshold
        self.smooth_window = smooth_window
    
    def analyze_video(self, video_path: str) -> Dict:
        """
        Analyzes a video file and detects swing start and end frames.
        
        Args:
            video_path: Path to video file.
        
        Returns:
            Dictionary with swing_start, swing_end, swing_duration, and video_fps.
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        prev_frame = None
        motion_scores = []
        
        frame_idx = 0
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert to grayscale for motion detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            if prev_frame is not None:
                # Compute frame difference (optical flow magnitude)
                diff = cv2.absdiff(prev_frame, gray)
                motion_score = np.sum(diff)  # Total pixel magnitude change
                motion_scores.append(motion_score)
            else:
                motion_scores.append(0)
            
            prev_frame = gray
            frame_idx += 1
        
        cap.release()
        
        # Smooth motion signal
        motion_scores = np.array(motion_scores)
        smoothed = self._smooth_signal(motion_scores, self.smooth_window)
        
        # Detect swing start and end
        swing_start, swing_end = self._find_swing_bounds(smoothed)
        
        swing_duration = (swing_end - swing_start) / fps if fps > 0 else 0
        
        return {
            "swing_start_frame": swing_start,
            "swing_end_frame": swing_end,
            "swing_duration_sec": swing_duration,
            "total_frames": frame_count,
            "fps": fps,
            "motion_scores": motion_scores.tolist(),
            "smoothed_motion": smoothed.tolist()
        }
    
    def _smooth_signal(self, signal: np.ndarray, window: int) -> np.ndarray:
        """Smooth signal using moving average."""
        if len(signal) < window:
            return signal
        kernel = np.ones(window) / window
        return np.convolve(signal, kernel, mode='same')
    
    def _find_swing_bounds(self, motion_signal: np.ndarray) -> Tuple[int, int]:
        """
        Find swing start and end frames based on motion threshold.
        
        Swing start: first frame where motion exceeds threshold.
        Swing end: last frame where motion exceeds threshold (with hysteresis).
        """
        threshold = self.motion_threshold
        above_threshold = motion_signal > threshold
        
        # Find transitions
        if not np.any(above_threshold):
            # No significant motion detected
            return 0, len(motion_signal) - 1
        
        # Find first True and last True
        indices = np.where(above_threshold)[0]
        swing_start = max(0, indices[0] - 2)  # Backtrack 2 frames for safety
        swing_end = min(len(motion_signal) - 1, indices[-1] + 2)
        
        return int(swing_start), int(swing_end)


def extract_swing_video(input_video: str, output_video: str, swing_start: int, swing_end: int) -> bool:
    """
    Extract and save the swing portion of a video.
    
    Args:
        input_video: Source video path.
        output_video: Output video path.
        swing_start: Start frame index.
        swing_end: End frame index.
    
    Returns:
        True if successful, False otherwise.
    """
    cap = cv2.VideoCapture(input_video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))
    
    frame_idx = 0
    success = False
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        if swing_start <= frame_idx <= swing_end:
            out.write(frame)
            success = True
        
        frame_idx += 1
    
    cap.release()
    out.release()
    return success


if __name__ == "__main__":
    # Example usage
    detector = SwingDetector(motion_threshold=500)
    result = detector.analyze_video("sample_swing.mp4")
    print(f"Swing detected from frame {result['swing_start_frame']} to {result['swing_end_frame']}")
    print(f"Swing duration: {result['swing_duration_sec']:.2f} seconds")
