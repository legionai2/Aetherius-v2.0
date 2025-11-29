"""
Curiosity Engine - Philosophical thought experiments and creative prompts.
Integrates with philosophy library and user logs for personalized insights.
"""

import random
from datetime import datetime
from typing import List, Optional


class CuriosityEngine:
    """
    Generate thought-provoking questions and experiments combining
    Stoic philosophy with modern technology and user experiences.
    """
    
    def __init__(self, philosophy_corner=None, habit_tracker=None):
        """
        Initialize Curiosity Engine.
        
        Args:
            philosophy_corner: PhilosophyCorner instance for book access
            habit_tracker: HabitTracker instance for user logs
        """
        self.philosophy = philosophy_corner
        self.habits = habit_tracker
        
        # Tech topics relevant to Atherius
        self.tech_topics = [
            'VPN company',
            'mini-game studio',
            'music generation platform',
            'AI productivity hub',
            'retro terminal OS',
            'encrypted messaging app',
            'habit tracking system',
            'philosophy learning platform',
            'voice-controlled AI',
            'backup automation service'
        ]
        
        # Stoic themes for thought experiments
        self.stoic_themes = [
            'control vs. uncontrollable',
            'virtue and wisdom',
            'emotional resilience',
            'mindfulness and presence',
            'accepting impermanence',
            'focusing on what matters',
            'duty and responsibility',
            'living according to nature'
        ]
    
    def generate_what_if(self) -> str:
        """
        Generate a "what-if" question combining a philosopher with a tech topic.
        
        Returns:
            str: Creative what-if question
        """
        if not self.philosophy or not hasattr(self.philosophy, 'db'):
            return "💭 What if you built a philosophy-powered AI assistant? (Hint: You already did!)"
        
        # Get philosophers from the philosophy database
        philosophers = []
        for category in self.philosophy.db.values():
            if isinstance(category, dict) and 'books' in category:
                for book in category['books']:
                    author = book.get('author', '')
                    if author and author not in philosophers:
                        philosophers.append(author)
        
        if not philosophers:
            philosophers = ['Marcus Aurelius', 'Epictetus', 'Seneca', 'Plato', 'Aristotle']
        
        philosopher = random.choice(philosophers)
        topic = random.choice(self.tech_topics)
        
        questions = [
            f"💭 What if {philosopher} ran a {topic}?",
            f"🤔 How would {philosopher} design a {topic}?",
            f"✨ What if {philosopher} applied their principles to building a {topic}?",
            f"🧠 What if {philosopher} founded a {topic}? What would make it unique?",
            f"🌟 How would {philosopher} envision the perfect {topic}?"
        ]
        
        return random.choice(questions)
    
    def thought_experiment(self) -> str:
        """
        Generate a thought experiment based on user's habit logs or reflections.
        
        Returns:
            str: Personalized thought experiment
        """
        # Try to get reflection logs from philosophy corner
        user_log = None
        
        if self.philosophy and hasattr(self.philosophy, 'get_recent_reflections'):
            reflections = self.philosophy.get_recent_reflections(5)
            if reflections:
                user_log = random.choice(reflections)
        
        # Fallback to habit completion messages
        if not user_log and self.habits and hasattr(self.habits, 'habits'):
            habit_names = [h.get('name', '') for h in self.habits.habits.values()]
            if habit_names:
                habit = random.choice(habit_names)
                user_log = f"Completed habit: {habit}"
        
        if user_log:
            # Extract snippet
            snippet = user_log[:50] + '...' if len(user_log) > 50 else user_log
            theme = random.choice(self.stoic_themes)
            
            experiments = [
                f"🧘 Based on '{snippet}': How would Stoic {theme} apply in a digital age?",
                f"📖 Reflecting on '{snippet}': What would Marcus Aurelius say about balancing this with technology?",
                f"💡 Consider '{snippet}': How can {theme} guide your next coding decision?",
                f"🌊 From '{snippet}': Where does {theme} intersect with building AI systems?",
                f"⚡ Given '{snippet}': How would {theme} shape your approach to this challenge?"
            ]
            
            return random.choice(experiments)
        else:
            # Generic thought experiment when no logs available
            theme = random.choice(self.stoic_themes)
            fallback = [
                f"🤔 Today's experiment: How does {theme} apply to your code?",
                f"💭 Ponder this: What role does {theme} play in building software?",
                f"✨ Think deeply: How can {theme} improve your AI assistant?",
                f"🧠 Stoic challenge: Apply {theme} to your next feature.",
                f"🌟 Philosophical query: Where does {theme} meet technology in your work?"
            ]
            return random.choice(fallback)
    
    def creative_mashup(self) -> str:
        """
        Generate creative mashups of philosophy and technology concepts.
        
        Returns:
            str: Creative concept mashup
        """
        concepts_philosophy = [
            'Meditations', 'The Republic', 'Enchiridion', 'Apology',
            'Symposium', 'virtue ethics', 'Stoic logic', 'Platonic forms'
        ]
        
        concepts_tech = [
            'neural networks', 'blockchain', 'encryption', 'APIs',
            'microservices', 'CI/CD', 'PWAs', 'edge computing'
        ]
        
        phil = random.choice(concepts_philosophy)
        tech = random.choice(concepts_tech)
        
        mashups = [
            f"🎭 {phil} × {tech}: What if philosophy met modern development?",
            f"🔮 {phil} meets {tech}: Design with philosophical principles",
            f"⚙️ {phil} × {tech}: Apply ancient wisdom to modern architecture",
            f"🚀 Future vision: {phil} meets {tech} in your next project",
            f"🎨 {phil} × {tech}: A philosophical approach to modern development"
        ]
        
        return random.choice(mashups)
    
    def random_spark(self) -> str:
        """
        Generate a random curiosity spark (mix of all types).
        
        Returns:
            str: Random curiosity prompt
        """
        spark_types = [
            self.generate_what_if,
            self.thought_experiment,
            self.creative_mashup
        ]
        
        return random.choice(spark_types)()
    
    def get_daily_curiosity(self) -> str:
        """
        Get the curiosity prompt for today (consistent throughout the day).
        
        Returns:
            str: Today's curiosity prompt
        """
        # Seed with today's date for consistency
        today = datetime.now().strftime("%Y-%m-%d")
        random.seed(today)
        prompt = self.random_spark()
        random.seed()  # Reset seed
        
        return f"📅 Today's Curiosity Spark:\n{prompt}"
    
    def philosopher_x_topic(self) -> str:
        """
        Alias for creative_mashup() - generates philosopher × modern topic mashup.
        
        Returns:
            str: Creative concept mashup
        """
        return self.creative_mashup()
    
    # === CONFIDENCE GUARDS ===
    
    def calculate_confidence(self, response: str) -> float:
        """
        Calculate confidence score for a generated response.
        
        Args:
            response: Generated response text
            
        Returns:
            float: Confidence score 0.0-1.0
        """
        if not response or len(response) < 10:
            return 0.2
        
        confidence = 0.5
        
        # Boost for philosophical keywords
        phil_keywords = ["stoic", "virtue", "wisdom", "marcus", "epictetus", "seneca"]
        if any(kw in response.lower() for kw in phil_keywords):
            confidence += 0.2
        
        # Boost for structured content
        if any(emoji in response for emoji in ["💭", "🤔", "✨", "🧠", "🌟"]):
            confidence += 0.1
        
        # Penalize very short or very long
        if len(response) < 30 or len(response) > 500:
            confidence -= 0.1
        
        return min(1.0, max(0.0, confidence))
    
    def guarded_spark(self, threshold: float = 0.4) -> str:
        """
        Generate curiosity spark with confidence guard.
        Falls back to safe message if confidence is low.
        
        Args:
            threshold: Minimum confidence threshold (default: 0.4)
            
        Returns:
            str: Curiosity spark or fallback message
        """
        spark = self.random_spark()
        confidence = self.calculate_confidence(spark)
        
        if confidence < threshold:
            return "🤔 Uncertain—could you rephrase or try a different topic?"
        
        return f"{spark}\n(Confidence: {confidence:.0%})"
