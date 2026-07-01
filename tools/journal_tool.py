from datetime import datetime, timedelta
import json
import os

class JournalTool:
    """Tool for writing, reading, and reflecting on journal entries."""
    
    def __init__(self, journal_dir="./content/journal"):
        self.journal_dir = journal_dir
        os.makedirs(journal_dir, exist_ok=True)
    
    def write_entry(self, content, tags=None, mood=None):
        """Write a new journal entry."""
        today = datetime.now().strftime("%Y-%m-%d")
        entry = {
            "date": today,
            "content": content,
            "tags": tags or [],
            "mood": mood,
            "timestamp": datetime.now().isoformat()
        }
        
        filename = f"{self.journal_dir}/{today}.json"
        
        # Check if entry for today exists
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                entries = json.load(f)
                if not isinstance(entries, list):
                    entries = [entries]
            entries.append(entry)
        else:
            entries = [entry]
            
        with open(filename, 'w') as f:
            json.dump(entries, f, indent=2)
            
        return f"Journal entry saved for {today}"
    
    def read_entry(self, date=None):
        """Read a journal entry by date."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
            
        filename = f"{self.journal_dir}/{date}.json"
        if not os.path.exists(filename):
            return f"No journal entry found for {date}"
            
        with open(filename, 'r') as f:
            entries = json.load(f)
            
        return entries
    
    def reflect(self, days=7):
        """Reflect on recent journal entries."""
        today = datetime.now()
        entries = []
        
        for i in range(days):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            filename = f"{self.journal_dir}/{date}.json"
            if os.path.exists(filename):
                with open(filename, 'r') as f:
                    day_entries = json.load(f)
                    if isinstance(day_entries, list):
                        entries.extend(day_entries)
                    else:
                        entries.append(day_entries)
        
        # Analyze patterns, moods, recurring themes
        themes = self._extract_themes(entries)
        moods = self._analyze_moods(entries)
        
        return {
            "entries_analyzed": len(entries),
            "period": f"Last {days} days",
            "themes": themes,
            "moods": moods,
            "entries": entries
        }
    
    def _extract_themes(self, entries):
        """Extract common themes from entries."""
        # This is a simple implementation that could be enhanced with NLP
        all_tags = []
        for entry in entries:
            if "tags" in entry and entry["tags"]:
                all_tags.extend(entry["tags"])
        
        # Count occurrences of each tag
        tag_counts = {}
        for tag in all_tags:
            if tag in tag_counts:
                tag_counts[tag] += 1
            else:
                tag_counts[tag] = 1
        
        # Sort by count
        sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [{"tag": tag, "count": count} for tag, count in sorted_tags[:5]]
    
    def _analyze_moods(self, entries):
        """Analyze mood patterns in entries."""
        moods = []
        for entry in entries:
            if "mood" in entry and entry["mood"]:
                moods.append(entry["mood"])
        
        # Count occurrences of each mood
        mood_counts = {}
        for mood in moods:
            if mood in mood_counts:
                mood_counts[mood] += 1
            else:
                mood_counts[mood] = 1
        
        # Sort by count
        sorted_moods = sorted(mood_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [{"mood": mood, "count": count} for mood, count in sorted_moods]
