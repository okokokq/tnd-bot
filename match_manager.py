import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional

class MatchManager:
    def __init__(self, data_file: str = "data/matches.json"):
        self.data_file = data_file
        self.ensure_data_file()
    
    def ensure_data_file(self):
        """Ensure the data directory and file exist"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        
        if not os.path.exists(self.data_file):
            self.save_data({"matches": {}, "next_id": 1})
    
    def load_data(self) -> Dict:
        """Load match data from JSON file"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"matches": {}, "next_id": 1}
    
    def save_data(self, data: Dict):
        """Save match data to JSON file"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    
    def create_match(
        self,
        team_role_id: int,
        team_name: str,
        match_time: datetime,
        description: str,
        image_url: Optional[str] = None,
        created_by: Optional[int] = None
    ) -> int:
        """Create a new match and return its ID"""
        data = self.load_data()
        
        match_id = data["next_id"]
        
        match_data = {
            "id": match_id,
            "team_role_id": team_role_id,
            "team_name": team_name,
            "match_time": match_time.isoformat(),
            "description": description,
            "image_url": image_url,
            "created_by": created_by,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "active",
            "reminders_sent": {
                "10_minutes": False,
                "3_minutes": False
            }
        }
        
        data["matches"][str(match_id)] = match_data
        data["next_id"] += 1
        
        self.save_data(data)
        return match_id
    
    def get_match(self, match_id: int) -> Optional[Dict]:
        """Get a match by ID"""
        data = self.load_data()
        return data["matches"].get(str(match_id))
    
    def end_match(self, match_id: int) -> bool:
        """End a match by setting its status to ended"""
        data = self.load_data()
        
        if str(match_id) in data["matches"]:
            data["matches"][str(match_id)]["status"] = "ended"
            data["matches"][str(match_id)]["ended_at"] = datetime.now(timezone.utc).isoformat()
            self.save_data(data)
            return True
        
        return False
    
    def get_active_matches(self) -> List[Dict]:
        """Get all active matches"""
        data = self.load_data()
        
        active_matches = []
        for match in data["matches"].values():
            if match["status"] == "active":
                active_matches.append(match)
        
        # Sort by match time
        active_matches.sort(key=lambda x: x["match_time"])
        return active_matches
    
    def get_matches_for_reminders(self) -> List[Dict]:
        """Get matches that might need reminders"""
        data = self.load_data()
        
        matches_for_reminders = []
        now = datetime.now(timezone.utc)
        
        for match in data["matches"].values():
            if match["status"] == "active":
                match_time = datetime.fromisoformat(match["match_time"].replace('Z', '+00:00'))
                
                # Only consider matches that haven't started yet
                if match_time > now:
                    matches_for_reminders.append(match)
        
        return matches_for_reminders
    
    def update_reminder_status(self, match_id: int, reminder_type: str):
        """Mark a reminder as sent for a match"""
        data = self.load_data()
        
        if str(match_id) in data["matches"]:
            data["matches"][str(match_id)]["reminders_sent"][reminder_type] = True
            self.save_data(data)
    
    def get_total_matches(self) -> int:
        """Get total number of matches created"""
        data = self.load_data()
        return len(data["matches"])
    
    def get_active_matches_count(self) -> int:
        """Get number of active matches"""
        return len(self.get_active_matches())
