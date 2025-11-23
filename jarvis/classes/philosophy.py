"""
Philosophy Corner for Stoic wisdom and daily reflection rituals.

Provides random Stoic quotes, daily ritual prompts, and reflection logging
to help build a mindful, intentional practice.
"""

import json
import random
from datetime import datetime

PHILOSOPHY_DB_FILE = "philosophy_corner.json"
REFLECTIONS_LOG = "reflections.log"

# Default philosophy database
philosophy_db = {
    "stoic_quotes": [
        {"author": "Marcus Aurelius", "quote": "You have power over your mind - not outside events. Realize this, and you will find strength.", "theme": "control"},
        {"author": "Epictetus", "quote": "It's not what happens to you, but how you react to it that matters.", "theme": "reaction"},
        {"author": "Seneca", "quote": "We suffer more often in imagination than in reality.", "theme": "anxiety"},
        {"author": "Marcus Aurelius", "quote": "The impediment to action advances action. What stands in the way becomes the way.", "theme": "obstacles"},
        {"author": "Epictetus", "quote": "There is only one way to happiness and that is to cease worrying about things beyond our control.", "theme": "control"},
        {"author": "Seneca", "quote": "Luck is what happens when preparation meets opportunity.", "theme": "opportunity"},
        {"author": "Marcus Aurelius", "quote": "Waste no more time arguing about what a good man should be. Be one.", "theme": "action"},
    ],
    "philosophy_books": [
        "Meditations by Marcus Aurelius",
        "The Republic by Plato",
        "Nicomachean Ethics by Aristotle",
        "The Discourses by Epictetus",
        "Letters from a Stoic by Seneca",
        "The Symposium by Plato",
        "Apology by Plato",
        "On the Shortness of Life by Seneca",
        "Enchiridion by Epictetus",
        "The Prince by Niccolò Machiavelli",
        "Beyond Good and Evil by Friedrich Nietzsche",
        "Thus Spoke Zarathustra by Friedrich Nietzsche",
        "The Gay Science by Friedrich Nietzsche",
        "Critique of Pure Reason by Immanuel Kant",
        "Groundwork of the Metaphysics of Morals by Immanuel Kant",
        "Being and Time by Martin Heidegger",
        "Phenomenology of Spirit by Georg Wilhelm Friedrich Hegel",
        "The World as Will and Representation by Arthur Schopenhauer",
        "Either/Or by Søren Kierkegaard",
        "Fear and Trembling by Søren Kierkegaard",
        "The Sickness Unto Death by Søren Kierkegaard",
        "The Communist Manifesto by Karl Marx",
        "Capital by Karl Marx",
        "On Liberty by John Stuart Mill",
        "Utilitarianism by John Stuart Mill",
        "A Treatise of Human Nature by David Hume",
        "An Enquiry Concerning Human Understanding by David Hume",
        "Ethics by Baruch Spinoza",
        "Discourse on Method by René Descartes",
        "Meditations on First Philosophy by René Descartes",
        "Leviathan by Thomas Hobbes",
        "Two Treatises of Government by John Locke",
        "An Essay Concerning Human Understanding by John Locke",
        "Confessions by Augustine of Hippo",
        "The City of God by Augustine of Hippo",
        "Summa Theologica by Thomas Aquinas",
        "The Social Contract by Jean-Jacques Rousseau",
        "Candide by Voltaire",
        "The Birth of Tragedy by Friedrich Nietzsche",
        "Twilight of the Idols by Friedrich Nietzsche",
        "On the Genealogy of Morals by Friedrich Nietzsche",
        "Daybreak by Friedrich Nietzsche",
        "The Stranger by Albert Camus",
        "The Myth of Sisyphus by Albert Camus",
        "Being and Nothingness by Jean-Paul Sartre",
        "Existentialism is a Humanism by Jean-Paul Sartre",
        "The Second Sex by Simone de Beauvoir",
        "Pensées by Blaise Pascal",
        "The Tao Te Ching by Laozi",
        "The Analects by Confucius"
    ],
    "book_blurbs": {
        "Meditations by Marcus Aurelius": "Personal reflections of the Roman Emperor, offering timeless Stoic wisdom on living a virtuous life.",
        "The Republic by Plato": "Plato's masterwork exploring justice, the ideal state, and the nature of reality through Socratic dialogue.",
        "Nicomachean Ethics by Aristotle": "Aristotle's exploration of virtue, happiness, and the good life through practical wisdom.",
        "The Discourses by Epictetus": "Teachings of the former slave turned Stoic philosopher on freedom, choice, and resilience.",
        "Letters from a Stoic by Seneca": "Personal letters offering practical Stoic advice on life's challenges and finding tranquility.",
        "Beyond Good and Evil by Friedrich Nietzsche": "Nietzsche's critique of traditional morality and exploration of the will to power.",
        "Thus Spoke Zarathustra by Friedrich Nietzsche": "A philosophical novel introducing the concept of the Übermensch and eternal recurrence.",
        "Critique of Pure Reason by Immanuel Kant": "Kant's revolutionary work examining the limits and scope of human reason.",
        "Being and Time by Martin Heidegger": "Fundamental inquiry into the meaning of being and human existence.",
        "The Stranger by Albert Camus": "Existential novel exploring absurdism through the story of an emotionally detached man.",
        "The Myth of Sisyphus by Albert Camus": "Philosophical essay on the absurdity of existence and finding meaning in struggle.",
        "Being and Nothingness by Jean-Paul Sartre": "Existentialist masterpiece on consciousness, freedom, and bad faith.",
        "The Tao Te Ching by Laozi": "Ancient Chinese text on living in harmony with the Tao (the Way).",
        "The Analects by Confucius": "Collection of Confucius' sayings on ethics, politics, and personal conduct."
    },
    "rituals": {
        "morning_reflection": [
            "What virtues (wisdom, courage, justice, temperance) will you practice today?",
            "Anticipate one potential challenge today and plan your calm response.",
            "What is the most important thing you want to accomplish today?"
        ],
        "evening_review": [
            "What went well today? What could you improve?",
            "Name three things you're grateful for from the day.",
            "How did you demonstrate your values today?"
        ],
        "negative_visualization": [
            "Visualize losing something valuable (e.g., health or a possession). How would you adapt?",
            "Imagine your worst-case scenario today. How would you handle it with grace?"
        ],
        "voluntary_discomfort": [
            "Suggest a small challenge: Skip a comfort today (e.g., cold shower) and reflect on the mindset shift.",
            "Choose one luxury to do without today. Notice your reaction."
        ],
        "memento_mori": [
            "Remember: You could leave life right now. What bold action will you take today to live fully?",
            "If today were your last, what would you prioritize?"
        ]
    }
}


class PhilosophyCorner:
    """
    Philosophy Corner for Stoic wisdom and daily reflection rituals.
    
    Provides random Stoic quotes, daily ritual prompts, and reflection logging
    to help build a mindful, intentional practice.
    """
    
    def __init__(self, db_file=PHILOSOPHY_DB_FILE):
        """Load philosophy database from JSON file."""
        try:
            with open(db_file, 'r') as f:
                self.db = json.load(f)
        except FileNotFoundError:
            self.db = philosophy_db  # Fallback to default
        
        self.books = self.db.get('philosophy_books', philosophy_db['philosophy_books'])
        self.book_blurbs = self.db.get('book_blurbs', philosophy_db.get('book_blurbs', {}))

    def get_daily_prompt(self, ritual_type=None):
        """
        Get a random daily ritual prompt.
        
        Args:
            ritual_type (str): Specific ritual type or None for random
            
        Returns:
            str: Ritual prompt question
        """
        if not ritual_type:
            ritual_type = random.choice(list(self.db.get('rituals', {}).keys()))
        prompts = self.db['rituals'].get(ritual_type, [])
        return random.choice(prompts) if prompts else "No prompts available for this ritual."

    def get_quote(self, theme=None):
        """
        Get a random Stoic quote, optionally filtered by theme.
        
        Args:
            theme (str): Filter by theme (control, reaction, anxiety, etc.)
            
        Returns:
            dict: Quote with author, text, and theme
        """
        quotes = self.db.get('stoic_quotes', [])
        if theme:
            quotes = [q for q in quotes if q['theme'] == theme]
        if not quotes:
            return {"author": "Unknown", "quote": "No quotes found for this theme.", "theme": "none"}
        return random.choice(quotes)
    
    def get_random_quote(self):
        """
        Get a random Stoic quote (alias for get_quote with no theme filter).
        
        Returns:
            dict: Quote with author, text, and theme
        """
        return self.get_quote()
    
    def search_quotes(self, keyword):
        """
        Search quotes by keyword in quote text or author name.
        
        Args:
            keyword (str): Search keyword
            
        Returns:
            list: Matching quotes
        """
        if not keyword:
            return []
        
        keyword_lower = keyword.lower()
        quotes = self.db.get('stoic_quotes', [])
        
        results = []
        for quote in quotes:
            # Search in quote text and author name
            if (keyword_lower in quote.get('quote', '').lower() or 
                keyword_lower in quote.get('author', '').lower()):
                results.append(quote)
        
        return results
    
    def get_ritual(self):
        """
        Get a random daily ritual prompt (alias for get_daily_prompt).
        
        Returns:
            str: Ritual prompt question
        """
        return self.get_daily_prompt()

    def log_reflection(self, user_input):
        """
        Save user reflection to log file.
        
        Args:
            user_input (str): User's reflection text
            
        Returns:
            str: Confirmation message
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {user_input}\n"
        with open(REFLECTIONS_LOG, 'a') as f:
            f.write(log_entry)
        return "Reflection logged successfully."
    
    def search_books(self, query):
        """
        Search philosophy books by title or author.
        
        Args:
            query (str): Search query
            
        Returns:
            list: Matching book titles with blurbs
        """
        if not query:
            return []
        
        query_lower = query.lower()
        results = []
        
        for book in self.books:
            if query_lower in book.lower():
                results.append({
                    'title': book,
                    'blurb': self.book_blurbs.get(book, 'A classic work of philosophy.')
                })
        
        return results
    
    def filter_by_author(self, author):
        """
        Filter books by author name.
        
        Args:
            author (str): Author name
            
        Returns:
            list: Books by specified author with blurbs
        """
        if not author:
            return []
        
        author_lower = author.lower()
        results = []
        
        for book in self.books:
            if author_lower in book.lower():
                results.append({
                    'title': book,
                    'blurb': self.book_blurbs.get(book, 'A classic work of philosophy.')
                })
        
        return results
    
    def get_all_books(self):
        """
        Get all philosophy books with blurbs.
        
        Returns:
            list: All books with blurbs
        """
        return [
            {
                'title': book,
                'blurb': self.book_blurbs.get(book, 'A classic work of philosophy.')
            }
            for book in self.books
        ]
