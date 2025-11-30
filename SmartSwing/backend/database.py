"""
database.py — Session storage and retrieval

Manages persistent storage of swing analysis sessions using SQLite.
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional


class SwingDatabase:
    """
    Manages SQLite database for swing sessions.
    """
    
    def __init__(self, db_path: str = "smartswing.db"):
        """
        Args:
            db_path: Path to SQLite database file.
        """
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database schema if not exists."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    video_filename TEXT,
                    swing_duration_sec REAL,
                    swing_start_frame INTEGER,
                    swing_end_frame INTEGER,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Scores table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scores (
                    score_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    overall_score REAL,
                    score_category TEXT,
                    plane_consistency REAL,
                    path_quality REAL,
                    rotation_separation REAL,
                    rotation_sync REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                )
            """)
            
            # Metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    metric_name TEXT,
                    metric_value REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                )
            """)
            
            # Recommendations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS recommendations (
                    rec_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    recommendation TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                )
            """)
            
            conn.commit()
    
    def save_session(self, session_id: str, user_id: str, analysis_data: Dict) -> bool:
        """
        Save a swing analysis session.
        
        Args:
            session_id: Unique session identifier.
            user_id: User identifier.
            analysis_data: Dictionary with analysis results.
        
        Returns:
            True if successful.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Save session metadata
                cursor.execute("""
                    INSERT INTO sessions 
                    (session_id, user_id, timestamp, video_filename, swing_duration_sec, 
                     swing_start_frame, swing_end_frame)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_id,
                    user_id,
                    analysis_data.get("timestamp", datetime.now().isoformat()),
                    analysis_data.get("video_filename", ""),
                    analysis_data.get("swing_duration_sec", 0),
                    analysis_data.get("swing_start_frame", 0),
                    analysis_data.get("swing_end_frame", 0)
                ))
                
                # Save score
                score_data = analysis_data.get("score_report", {})
                components = score_data.get("component_scores", {})
                
                cursor.execute("""
                    INSERT INTO scores 
                    (session_id, overall_score, score_category, plane_consistency, 
                     path_quality, rotation_separation, rotation_sync)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_id,
                    score_data.get("overall_score", 0),
                    score_data.get("score_category", ""),
                    components.get("plane_consistency", 0),
                    components.get("path_quality", 0),
                    components.get("rotation_separation", 0),
                    components.get("rotation_sync", 0)
                ))
                
                # Save recommendations
                for rec in score_data.get("recommendations", []):
                    cursor.execute("""
                        INSERT INTO recommendations (session_id, recommendation)
                        VALUES (?, ?)
                    """, (session_id, rec))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"Error saving session: {e}")
            return False
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """
        Retrieve a session by ID.
        
        Args:
            session_id: Session identifier.
        
        Returns:
            Session data dictionary or None.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
                session = cursor.fetchone()
                
                if not session:
                    return None
                
                cursor.execute("SELECT * FROM scores WHERE session_id = ?", (session_id,))
                score = cursor.fetchone()
                
                cursor.execute("SELECT recommendation FROM recommendations WHERE session_id = ?", 
                             (session_id,))
                recommendations = [row[0] for row in cursor.fetchall()]
                
                return {
                    "session_id": session["session_id"],
                    "user_id": session["user_id"],
                    "timestamp": session["timestamp"],
                    "swing_duration_sec": session["swing_duration_sec"],
                    "score": dict(score) if score else None,
                    "recommendations": recommendations
                }
        except Exception as e:
            print(f"Error retrieving session: {e}")
            return None
    
    def get_user_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        """
        Retrieve all sessions for a user.
        
        Args:
            user_id: User identifier.
            limit: Maximum number of sessions to return.
        
        Returns:
            List of session dictionaries.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT s.session_id, s.timestamp, sc.overall_score, sc.score_category
                    FROM sessions s
                    LEFT JOIN scores sc ON s.session_id = sc.session_id
                    WHERE s.user_id = ?
                    ORDER BY s.timestamp DESC
                    LIMIT ?
                """, (user_id, limit))
                
                sessions = []
                for row in cursor.fetchall():
                    sessions.append({
                        "session_id": row["session_id"],
                        "timestamp": row["timestamp"],
                        "overall_score": row["overall_score"],
                        "score_category": row["score_category"]
                    })
                
                return sessions
        except Exception as e:
            print(f"Error retrieving user history: {e}")
            return []
    
    def get_user_stats(self, user_id: str) -> Dict:
        """
        Get aggregate statistics for a user.
        
        Args:
            user_id: User identifier.
        
        Returns:
            Dictionary with aggregate stats.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT COUNT(*) as session_count, AVG(sc.overall_score) as avg_score,
                           MAX(sc.overall_score) as best_score, MIN(sc.overall_score) as worst_score
                    FROM sessions s
                    LEFT JOIN scores sc ON s.session_id = sc.session_id
                    WHERE s.user_id = ?
                """, (user_id,))
                
                stats = cursor.fetchone()
                
                return {
                    "session_count": stats[0] if stats[0] else 0,
                    "average_score": round(stats[1], 1) if stats[1] else 0,
                    "best_score": round(stats[2], 1) if stats[2] else 0,
                    "worst_score": round(stats[3], 1) if stats[3] else 0
                }
        except Exception as e:
            print(f"Error retrieving user stats: {e}")
            return {}


if __name__ == "__main__":
    db = SwingDatabase()
    print("Database initialized successfully")
