"""
visual_feedback.py — Video overlay generation with swing plane lines and corrective guidance

Creates annotated video overlays showing swing plane, club path, and corrective cues.
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple


class VisualFeedbackGenerator:
    """
    Generates visual overlays and feedback on video frames.
    """
    
    def __init__(self, frame_width: int = 1280, frame_height: int = 720):
        """
        Args:
            frame_width: Video frame width.
            frame_height: Video frame height.
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
    
    def draw_swing_plane(self, frame: np.ndarray, keypoints: Dict) -> np.ndarray:
        """
        Draw swing plane reference line on frame.
        
        Args:
            frame: Input image.
            keypoints: Keypoint dictionary.
        
        Returns:
            Frame with swing plane overlay.
        """
        output = frame.copy()
        
        if "left_shoulder" not in keypoints or "right_shoulder" not in keypoints:
            return output
        
        left_sh = keypoints["left_shoulder"]
        right_sh = keypoints["right_shoulder"]
        
        # Draw shoulder line (represents swing plane)
        p1 = (int(left_sh["x"]), int(left_sh["y"]))
        p2 = (int(right_sh["x"]), int(right_sh["y"]))
        
        cv2.line(output, p1, p2, (255, 0, 0), 3)
        cv2.putText(output, "Swing Plane", (p1[0], p1[1] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        return output
    
    def draw_club_path(self, frame: np.ndarray, wrist_positions: List[Tuple]) -> np.ndarray:
        """
        Draw club path trajectory on frame.
        
        Args:
            frame: Input image.
            wrist_positions: List of (x, y) tuples representing wrist/club positions over time.
        
        Returns:
            Frame with club path overlay.
        """
        output = frame.copy()
        
        if len(wrist_positions) < 2:
            return output
        
        # Draw path as connected line segments with gradient color
        for i in range(len(wrist_positions) - 1):
            p1 = (int(wrist_positions[i][0]), int(wrist_positions[i][1]))
            p2 = (int(wrist_positions[i + 1][0]), int(wrist_positions[i + 1][1]))
            
            # Color gradient: green (early) to red (late)
            progress = i / len(wrist_positions)
            color = (0, int(255 * (1 - progress)), int(255 * progress))
            
            cv2.line(output, p1, p2, color, 2)
        
        # Mark start and end
        if wrist_positions:
            cv2.circle(output, (int(wrist_positions[0][0]), int(wrist_positions[0][1])), 
                      8, (0, 255, 0), -1)  # Green = start
            cv2.circle(output, (int(wrist_positions[-1][0]), int(wrist_positions[-1][1])), 
                      8, (0, 0, 255), -1)  # Red = end
        
        cv2.putText(output, "Club Path", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        return output
    
    def draw_error_annotations(self, frame: np.ndarray, errors: List[str]) -> np.ndarray:
        """
        Draw error messages on frame.
        
        Args:
            frame: Input image.
            errors: List of error strings.
        
        Returns:
            Frame with error annotations.
        """
        output = frame.copy()
        
        y_offset = self.frame_height - 150
        cv2.rectangle(output, (10, y_offset - 10), (self.frame_width - 10, self.frame_height - 10),
                     (0, 0, 0), -1)  # Black background
        
        cv2.putText(output, "Detected Issues:", (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (0, 255, 255), 2)
        
        for i, error in enumerate(errors[:3]):  # Show max 3 errors
            y_offset += 30
            cv2.putText(output, f"• {error}", (30, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 165, 255), 1)
        
        return output
    
    def draw_score_overlay(self, frame: np.ndarray, score: float, category: str) -> np.ndarray:
        """
        Draw score display on frame.
        
        Args:
            frame: Input image.
            score: Numerical score (0–100).
            category: Category string (e.g., "Good").
        
        Returns:
            Frame with score overlay.
        """
        output = frame.copy()
        
        # Color based on score
        if score >= 85:
            color = (0, 255, 0)  # Green
        elif score >= 70:
            color = (0, 255, 255)  # Yellow
        elif score >= 55:
            color = (0, 165, 255)  # Orange
        else:
            color = (0, 0, 255)  # Red
        
        # Draw score box
        box_w = 300
        box_h = 120
        x_offset = self.frame_width - box_w - 20
        y_offset = 20
        
        cv2.rectangle(output, (x_offset, y_offset), 
                     (x_offset + box_w, y_offset + box_h), color, -1)
        cv2.rectangle(output, (x_offset, y_offset), 
                     (x_offset + box_w, y_offset + box_h), (255, 255, 255), 2)
        
        # Text
        cv2.putText(output, f"Score: {score:.1f}/100", 
                   (x_offset + 20, y_offset + 40), cv2.FONT_HERSHEY_SIMPLEX, 
                   1.0, (255, 255, 255), 2)
        cv2.putText(output, f"Category: {category}", 
                   (x_offset + 20, y_offset + 80), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7, (255, 255, 255), 1)
        
        return output
    
    def draw_recommendations(self, frame: np.ndarray, recommendations: List[str]) -> np.ndarray:
        """
        Draw recommendations on frame.
        
        Args:
            frame: Input image.
            recommendations: List of recommendation strings.
        
        Returns:
            Frame with recommendations.
        """
        output = frame.copy()
        
        # Draw recommendation box on left side
        box_h = 30 + len(recommendations) * 30
        cv2.rectangle(output, (10, 10), (350, box_h), (0, 0, 0), -1)
        cv2.rectangle(output, (10, 10), (350, box_h), (100, 100, 255), 2)
        
        cv2.putText(output, "Tips:", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 255), 1)
        
        for i, rec in enumerate(recommendations[:2]):  # Show max 2 tips
            y = 60 + i * 30
            # Truncate text to fit
            rec_short = rec[:40] + "..." if len(rec) > 40 else rec
            cv2.putText(output, f"• {rec_short}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.4, (200, 200, 255), 1)
        
        return output
    
    def create_annotated_video(self, input_video: str, output_video: str, 
                              keypoints_seq: List[Dict], metrics: Dict, 
                              score_report: Dict) -> bool:
        """
        Create annotated video with all overlays.
        
        Args:
            input_video: Source video path.
            output_video: Output video path.
            keypoints_seq: List of keypoint dicts (one per frame).
            metrics: Biomechanical metrics.
            score_report: Scoring report.
        
        Returns:
            True if successful.
        """
        cap = cv2.VideoCapture(input_video)
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))
        
        frame_idx = 0
        errors = score_report.get("recommendations", [])[:2]
        score = score_report.get("overall_score", 50)
        category = score_report.get("score_category", "Average")
        recommendations = score_report.get("recommendations", [])
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Find matching keypoints for this frame
            frame_keypoints = None
            for kp in keypoints_seq:
                if kp.get("frame_idx") == frame_idx:
                    frame_keypoints = kp
                    break
            
            # Apply overlays
            if frame_keypoints:
                frame = self.draw_swing_plane(frame, frame_keypoints)
            
            frame = self.draw_score_overlay(frame, score, category)
            frame = self.draw_error_annotations(frame, errors)
            frame = self.draw_recommendations(frame, recommendations)
            
            out.write(frame)
            frame_idx += 1
        
        cap.release()
        out.release()
        return True


if __name__ == "__main__":
    print("VisualFeedbackGenerator ready for use")
