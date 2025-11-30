"""
scoring.py — Swing Accuracy Score algorithm

Generates a comprehensive 0–100 Swing Accuracy Score based on multiple biomechanical factors.
"""

from typing import Dict


class SwingScorer:
    """
    Computes Swing Accuracy Score (0–100) from biomechanical metrics.
    """
    
    # Weight distribution for overall score
    WEIGHTS = {
        "plane_consistency": 0.30,      # Backswing plane consistency
        "path_quality": 0.25,           # Club path smoothness and efficiency
        "rotation_separation": 0.20,    # Shoulder-hip separation (power generation)
        "rotation_sync": 0.15,          # Rotation synchronization
        "impact_position": 0.10         # Estimated impact position quality
    }
    
    def __init__(self):
        """Initialize scorer with default weights."""
        pass
    
    def compute_overall_score(self, metrics: Dict) -> Dict:
        """
        Compute overall Swing Accuracy Score (0–100).
        
        Args:
            metrics: Dictionary from BiomechanicsAnalyzer.compute_all_metrics().
        
        Returns:
            Dictionary with overall score and component scores.
        """
        scores = {}
        weighted_sum = 0.0
        
        # Extract component scores
        if "swing_plane" in metrics:
            plane_score = metrics["swing_plane"].get("plane_consistency_score", 50)
            scores["plane_consistency"] = plane_score
            weighted_sum += plane_score * self.WEIGHTS["plane_consistency"]
        
        if "club_path" in metrics:
            path_score = metrics["club_path"].get("path_smoothness_score", 50)
            scores["path_quality"] = path_score
            weighted_sum += path_score * self.WEIGHTS["path_quality"]
        
        if "rotation" in metrics:
            sep_score = metrics["rotation"].get("shoulder_hip_separation_score", 50)
            scores["rotation_separation"] = sep_score
            weighted_sum += sep_score * self.WEIGHTS["rotation_separation"]
            
            sync_score = metrics["rotation"].get("rotation_synchronization_score", 50)
            scores["rotation_sync"] = sync_score
            weighted_sum += sync_score * self.WEIGHTS["rotation_sync"]
        
        # Estimate impact position (simplified: assume good if other metrics are good)
        impact_score = (scores.get("plane_consistency", 50) + 
                       scores.get("path_quality", 50)) / 2
        scores["impact_position"] = impact_score
        weighted_sum += impact_score * self.WEIGHTS["impact_position"]
        
        overall_score = max(0, min(100, weighted_sum))
        
        return {
            "overall_score": float(overall_score),
            "component_scores": scores,
            "score_breakdown": self.WEIGHTS
        }
    
    def get_score_category(self, score: float) -> str:
        """
        Categorize score into performance tier.
        
        Args:
            score: Numerical score (0–100).
        
        Returns:
            Category string.
        """
        if score >= 85:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 55:
            return "Average"
        elif score >= 40:
            return "Below Average"
        else:
            return "Needs Improvement"
    
    def generate_score_report(self, metrics: Dict) -> Dict:
        """
        Generate a comprehensive scoring report.
        
        Args:
            metrics: Biomechanical metrics.
        
        Returns:
            Detailed report with score, category, and recommendations.
        """
        score_result = self.compute_overall_score(metrics)
        overall_score = score_result["overall_score"]
        category = self.get_score_category(overall_score)
        
        recommendations = self._generate_recommendations(score_result, metrics)
        
        return {
            "overall_score": overall_score,
            "score_category": category,
            "component_scores": score_result["component_scores"],
            "recommendations": recommendations,
            "timestamp": "2025-11-30"  # Use current time in production
        }
    
    def _generate_recommendations(self, score_result: Dict, metrics: Dict) -> List[str]:
        """
        Generate actionable recommendations based on weak areas.
        
        Args:
            score_result: Output from compute_overall_score().
            metrics: Raw biomechanical metrics.
        
        Returns:
            List of recommendation strings.
        """
        recommendations = []
        components = score_result["component_scores"]
        
        # Plane consistency
        if components.get("plane_consistency", 100) < 60:
            recommendations.append("Focus on maintaining a consistent swing plane. "
                                  "Record yourself from a side angle and track your shoulder line.")
        
        # Path quality
        if components.get("path_quality", 100) < 60:
            recommendations.append("Your club path has too much jerk/acceleration variance. "
                                  "Work on smooth, controlled transitions from backswing to downswing.")
        
        # Rotation separation
        if components.get("rotation_separation", 100) < 50:
            recommendations.append("Increase shoulder-hip separation for more power. "
                                  "Coil your shoulders more while keeping hips stable on the backswing.")
        
        # Rotation sync
        if components.get("rotation_sync", 100) < 60:
            recommendations.append("Improve rotation sequencing. Hips should lead shoulders in downswing.")
        
        if not recommendations:
            recommendations.append("Great swing! Continue working on consistency and incrementally increase swing speed.")
        
        return recommendations


if __name__ == "__main__":
    # Example usage
    scorer = SwingScorer()
    print("SwingScorer initialized with weights:", scorer.WEIGHTS)
