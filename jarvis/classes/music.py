"""
Music Module - MIDI riff generation based on mood and context.
"""

import random


class MusicModule:
    """
    Generate MIDI riffs based on mood and AURA integration.
    Simplified implementation without MIDI library dependencies.
    """
    
    def __init__(self, aura=None):
        """
        Initialize music module.
        
        Args:
            aura: AURA instance for mood-based recommendations
        """
        self.aura = aura
        self.moods = {
            'calm': ['C', 'G', 'Am', 'F'],
            'energetic': ['E', 'B', 'C#m', 'A'],
            'focus': ['Dm', 'Am', 'F', 'C'],
            'creative': ['D', 'A', 'Bm', 'G'],
            'relaxed': ['Em', 'C', 'G', 'D']
        }
        self.saved_riffs = []
    
    def generate_riff(self, mood='calm', length=8):
        """
        Generate a chord progression riff.
        
        Args:
            mood (str): Mood type (calm, energetic, focus, creative, relaxed)
            length (int): Number of chords in progression
            
        Returns:
            str: Generated riff as text
        """
        if mood not in self.moods:
            mood = 'calm'
        
        base_chords = self.moods[mood]
        riff = []
        for i in range(length):
            chord = random.choice(base_chords)
            riff.append(chord)
        
        riff_str = ' → '.join(riff)
        self.saved_riffs.append({'mood': mood, 'riff': riff_str})
        
        return f"🎵 {mood.capitalize()} Riff:\n{riff_str}"
    
    def get_mood_recommendation(self):
        """
        Get mood-based music recommendation using AURA.
        
        Returns:
            str: Recommendation message
        """
        if self.aura:
            context = self.aura.get_current_context()
            task_type = context.get('task_type', 'general')
            
            mood_map = {
                'code': 'focus',
                'meditation': 'calm',
                'exercise': 'energetic',
                'creative': 'creative',
                'general': 'relaxed'
            }
            recommended_mood = mood_map.get(task_type, 'calm')
            return self.generate_riff(recommended_mood)
        else:
            return self.generate_riff('calm')
    
    def list_saved_riffs(self):
        """
        List all saved riffs.
        
        Returns:
            str: Formatted list of riffs
        """
        if not self.saved_riffs:
            return "No saved riffs yet"
        
        output = "🎵 Saved Riffs:\n"
        for idx, riff in enumerate(self.saved_riffs[-10:], 1):
            output += f"{idx}. [{riff['mood']}] {riff['riff']}\n"
        return output
