"""
Prioritization Framework (MoSCoW Method) for Atherius
Helps organize feature development with Must/Should/Could/Won't categories
"""

import json
import os
from typing import Dict, List, Optional

class PrioritizationFramework:
    """MoSCoW prioritization framework for feature planning"""
    
    def __init__(self, file_path: str = "prioritization.json"):
        """
        Initialize prioritization framework
        
        Args:
            file_path: Path to JSON file for storing features
        """
        self.file_path = file_path
        self.features = self.load_features()
    
    def load_features(self) -> Dict[str, List[str]]:
        """Load features from JSON file"""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            'must': [],
            'should': [],
            'could': [],
            'wont': []
        }
    
    def save_features(self) -> None:
        """Save features to JSON file"""
        with open(self.file_path, 'w') as f:
            json.dump(self.features, f, indent=2)
    
    def add_feature(self, feature: str, category: str) -> str:
        """
        Add feature to a priority category
        
        Args:
            feature: Feature description
            category: Priority (must/should/could/wont)
            
        Returns:
            Status message
        """
        category = category.lower()
        
        if category not in self.features:
            return f"❌ Invalid category. Use: must, should, could, or wont"
        
        if feature in self.features[category]:
            return f"⚠️ Feature already in {category.upper()} category"
        
        self.features[category].append(feature)
        self.save_features()
        return f"✅ Added to {category.upper()}: {feature}"
    
    def remove_feature(self, feature: str, category: Optional[str] = None) -> str:
        """
        Remove feature from category
        
        Args:
            feature: Feature to remove
            category: Specific category, or search all if None
            
        Returns:
            Status message
        """
        if category:
            category = category.lower()
            if category in self.features and feature in self.features[category]:
                self.features[category].remove(feature)
                self.save_features()
                return f"✅ Removed from {category.upper()}"
        else:
            for cat in self.features:
                if feature in self.features[cat]:
                    self.features[cat].remove(feature)
                    self.save_features()
                    return f"✅ Removed from {cat.upper()}"
        
        return "❌ Feature not found"
    
    def move_feature(self, feature: str, from_cat: str, to_cat: str) -> str:
        """Move feature between categories"""
        from_cat = from_cat.lower()
        to_cat = to_cat.lower()
        
        if from_cat not in self.features or to_cat not in self.features:
            return "❌ Invalid category"
        
        if feature in self.features[from_cat]:
            self.features[from_cat].remove(feature)
            self.features[to_cat].append(feature)
            self.save_features()
            return f"✅ Moved {feature} from {from_cat.upper()} to {to_cat.upper()}"
        
        return "❌ Feature not found in source category"
    
    def get_roadmap(self) -> str:
        """
        Generate formatted roadmap report
        
        Returns:
            Formatted MoSCoW roadmap
        """
        output = ["📋 Feature Roadmap (MoSCoW Method)\n"]
        
        categories = {
            'must': ('🔴 MUST HAVE', 'Critical features for MVP'),
            'should': ('🟡 SHOULD HAVE', 'Important but not critical'),
            'could': ('🟢 COULD HAVE', 'Nice to have if time permits'),
            'wont': ('⚫ WON\'T HAVE', 'Out of scope for now')
        }
        
        for cat, (title, desc) in categories.items():
            features = self.features.get(cat, [])
            if features:
                output.append(f"{title} ({desc}):")
                for i, feat in enumerate(features, 1):
                    output.append(f"  {i}. {feat}")
                output.append("")
        
        if not any(self.features.values()):
            return "No features in roadmap yet. Add with: dev add <feature> <category>"
        
        return "\n".join(output)
    
    def get_summary(self) -> Dict[str, int]:
        """Get count summary of features by category"""
        return {
            cat: len(feats) 
            for cat, feats in self.features.items()
        }
    
    def report(self) -> Dict[str, List[str]]:
        """Get full feature report (for integrations)"""
        return {
            cat: feats 
            for cat, feats in self.features.items() 
            if feats
        }
