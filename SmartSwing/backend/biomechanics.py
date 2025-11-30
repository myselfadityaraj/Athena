"""
biomechanics.py — Swing plane, club path, and rotation metrics

Computes key biomechanical metrics from keypoint sequences to assess swing mechanics.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional


class BiomechanicsAnalyzer:
    """
    Analyzes swing biomechanics using keypoint sequences.
    """
    
    def __init__(self):
        """Initialize analyzer."""
        pass
    
    def compute_swing_plane(self, keypoints_sequence: List[Dict]) -> Dict:
        """
        Compute the swing plane (vertical plane through shoulders and club path).
        
        Swing plane is typically defined by:
        - A reference line through shoulders
        - The club path relative to this plane
        
        Args:
            keypoints_sequence: List of keypoint dicts from frames.
        
        Returns:
            Dictionary with plane metrics (angle, consistency, deviation).
        """
        if not keypoints_sequence:
            return {"error": "Empty keypoint sequence"}
        
        # Extract shoulder positions throughout swing
        shoulder_lines = []
        
        for frame_kp in keypoints_sequence:
            if "left_shoulder" in frame_kp and "right_shoulder" in frame_kp:
                left_sh = frame_kp["left_shoulder"]
                right_sh = frame_kp["right_shoulder"]
                
                # Vector from right to left shoulder
                shoulder_vector = np.array([
                    left_sh["x"] - right_sh["x"],
                    left_sh["y"] - right_sh["y"]
                ])
                
                # Normalize
                norm = np.linalg.norm(shoulder_vector)
                if norm > 0:
                    shoulder_vector = shoulder_vector / norm
                    angle = np.arctan2(shoulder_vector[1], shoulder_vector[0]) * 180 / np.pi
                    shoulder_lines.append(angle)
        
        if not shoulder_lines:
            return {"error": "Insufficient keypoint data"}
        
        # Compute plane metrics
        plane_angle = np.mean(shoulder_lines)
        plane_consistency = 100 - min(100, np.std(shoulder_lines) * 5)  # Normalized std
        
        return {
            "mean_plane_angle": float(plane_angle),
            "plane_consistency_score": float(plane_consistency),
            "plane_std_dev": float(np.std(shoulder_lines))
        }
    
    def compute_club_path(self, keypoints_sequence: List[Dict]) -> Dict:
        """
        Estimate club path from wrist positions (proxy for club head).
        
        Args:
            keypoints_sequence: List of keypoint dicts.
        
        Returns:
            Dictionary with club path metrics.
        """
        if not keypoints_sequence:
            return {"error": "Empty keypoint sequence"}
        
        # For golf swing, the dominant side (right for right-handed) drives the club
        # Use right wrist as proxy for club head
        wrist_positions = []
        
        for frame_kp in keypoints_sequence:
            if "right_wrist" in frame_kp:
                wrist = frame_kp["right_wrist"]
                wrist_positions.append([wrist["x"], wrist["y"]])
        
        if len(wrist_positions) < 2:
            return {"error": "Insufficient wrist data"}
        
        wrist_positions = np.array(wrist_positions)
        
        # Compute path smoothness (velocity changes)
        velocity = np.diff(wrist_positions, axis=0)
        acceleration = np.diff(velocity, axis=0)
        
        # Path smoothness: lower jerk is better
        jerk = np.linalg.norm(np.diff(acceleration, axis=0), axis=1)
        smoothness_score = 100 - min(100, np.mean(jerk) * 10)  # Normalized
        
        # Path direction (should move forward/down then forward/up)
        total_displacement = wrist_positions[-1] - wrist_positions[0]
        path_length = np.sum([np.linalg.norm(v) for v in velocity])
        
        efficiency = (np.linalg.norm(total_displacement) / path_length * 100) if path_length > 0 else 0
        
        return {
            "path_smoothness_score": float(smoothness_score),
            "path_efficiency": float(min(100, efficiency)),
            "total_path_length": float(path_length)
        }
    
    def compute_rotation_stability(self, keypoints_sequence: List[Dict]) -> Dict:
        """
        Analyze shoulder and hip rotation, and rotation synchronization.
        
        Args:
            keypoints_sequence: List of keypoint dicts.
        
        Returns:
            Dictionary with rotation metrics.
        """
        if not keypoints_sequence:
            return {"error": "Empty keypoint sequence"}
        
        shoulder_angles = []
        hip_angles = []
        
        for frame_kp in keypoints_sequence:
            # Shoulder rotation
            if "left_shoulder" in frame_kp and "right_shoulder" in frame_kp:
                left_sh = frame_kp["left_shoulder"]
                right_sh = frame_kp["right_shoulder"]
                shoulder_vec = np.array([left_sh["x"] - right_sh["x"], left_sh["y"] - right_sh["y"]])
                sh_angle = np.arctan2(shoulder_vec[1], shoulder_vec[0]) * 180 / np.pi
                shoulder_angles.append(sh_angle)
            
            # Hip rotation
            if "left_hip" in frame_kp and "right_hip" in frame_kp:
                left_hp = frame_kp["left_hip"]
                right_hp = frame_kp["right_hip"]
                hip_vec = np.array([left_hp["x"] - right_hp["x"], left_hp["y"] - right_hp["y"]])
                hp_angle = np.arctan2(hip_vec[1], hip_vec[0]) * 180 / np.pi
                hip_angles.append(hp_angle)
        
        if not shoulder_angles or not hip_angles:
            return {"error": "Insufficient rotation data"}
        
        shoulder_angles = np.array(shoulder_angles)
        hip_angles = np.array(hip_angles)
        
        # Compute rotation ranges
        shoulder_rotation = np.max(shoulder_angles) - np.min(shoulder_angles)
        hip_rotation = np.max(hip_angles) - np.min(hip_angles)
        
        # Shoulder-hip separation (should have significant difference for power)
        separation = shoulder_rotation - hip_rotation
        separation_score = min(100, max(0, separation * 2))  # Normalized: target 30+ degrees
        
        # Rotation synchronization: correlation between shoulder and hip motion
        if len(shoulder_angles) > 1:
            correlation = np.corrcoef(shoulder_angles, hip_angles)[0, 1]
            sync_score = 100 - abs(correlation - 0.7) * 50  # Optimal correlation ~0.7
            sync_score = max(0, min(100, sync_score))
        else:
            sync_score = 50
        
        return {
            "shoulder_rotation_degrees": float(shoulder_rotation),
            "hip_rotation_degrees": float(hip_rotation),
            "shoulder_hip_separation_score": float(separation_score),
            "rotation_synchronization_score": float(sync_score)
        }
    
    def compute_all_metrics(self, keypoints_sequence: List[Dict]) -> Dict:
        """
        Compute all biomechanical metrics.
        
        Args:
            keypoints_sequence: List of keypoint dicts.
        
        Returns:
            Dictionary with all metrics.
        """
        metrics = {
            "swing_plane": self.compute_swing_plane(keypoints_sequence),
            "club_path": self.compute_club_path(keypoints_sequence),
            "rotation": self.compute_rotation_stability(keypoints_sequence)
        }
        return metrics


def detect_swing_errors(metrics: Dict) -> List[str]:
    """
    Detect common swing errors based on metrics.
    
    Args:
        metrics: Dictionary from compute_all_metrics.
    
    Returns:
        List of detected errors.
    """
    errors = []
    
    # Check plane consistency
    if "swing_plane" in metrics and "plane_consistency_score" in metrics["swing_plane"]:
        score = metrics["swing_plane"]["plane_consistency_score"]
        if score < 60:
            errors.append("Inconsistent swing plane detected")
    
    # Check club path
    if "club_path" in metrics and "path_smoothness_score" in metrics["club_path"]:
        score = metrics["club_path"]["path_smoothness_score"]
        if score < 50:
            errors.append("Jerky club path (excessive acceleration changes)")
    
    # Check shoulder-hip separation
    if "rotation" in metrics and "shoulder_hip_separation_score" in metrics["rotation"]:
        score = metrics["rotation"]["shoulder_hip_separation_score"]
        if score < 40:
            errors.append("Poor shoulder-hip separation (insufficient power)")
    
    # Check sync
    if "rotation" in metrics and "rotation_synchronization_score" in metrics["rotation"]:
        score = metrics["rotation"]["rotation_synchronization_score"]
        if score < 50:
            errors.append("Poor rotation synchronization")
    
    return errors


if __name__ == "__main__":
    # Example usage (requires keypoints)
    analyzer = BiomechanicsAnalyzer()
    print("BiomechanicsAnalyzer ready for use")
