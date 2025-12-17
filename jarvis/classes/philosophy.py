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
        {
            "author": "Marcus Aurelius",
            "quote": "You have power over your mind - not outside events. Realize this, and you will find strength.",
            "theme": "control",
        },
        {
            "author": "Epictetus",
            "quote": "It's not what happens to you, but how you react to it that matters.",
            "theme": "reaction",
        },
        {"author": "Seneca", "quote": "We suffer more often in imagination than in reality.", "theme": "anxiety"},
        {
            "author": "Marcus Aurelius",
            "quote": "The impediment to action advances action. What stands in the way becomes the way.",
            "theme": "obstacles",
        },
        {
            "author": "Epictetus",
            "quote": "There is only one way to happiness and that is to cease worrying about things beyond our control.",
            "theme": "control",
        },
        {
            "author": "Seneca",
            "quote": "Luck is what happens when preparation meets opportunity.",
            "theme": "opportunity",
        },
        {
            "author": "Marcus Aurelius",
            "quote": "Waste no more time arguing about what a good man should be. Be one.",
            "theme": "action",
        },
    ],
    "aurelius_musashi_fusion": [
        {
            "quote": "The inner fortress and the empty mind are one. Guard your thoughts, yet release attachment to them.",
            "theme": "mastery",
        },
        {
            "quote": "Like water, adapt to every vessel. Like the emperor, maintain your center regardless of circumstance.",
            "theme": "adaptability",
        },
        {
            "quote": "A thousand sword strokes practiced in stillness. A single thought mastered in chaos.",
            "theme": "discipline",
        },
        {"quote": "The obstacle is the way. The opponent is the teacher.", "theme": "obstacles"},
        {"quote": "Do not seek to follow the ancients; seek what they sought.", "theme": "wisdom"},
        {
            "quote": "In combat and in council, the same truth: act without hesitation, reflect without regret.",
            "theme": "action",
        },
        {"quote": "The sword that cuts through illusion is forged in daily practice of virtue.", "theme": "virtue"},
        {
            "quote": "Be like the mountain: unmoved by praise or blame. Be like the river: unstoppable in purpose.",
            "theme": "resilience",
        },
        {"quote": "Master the way of strategy, and no obstacle remains an obstacle.", "theme": "strategy"},
        {"quote": "What stands before you is training. Nothing more.", "theme": "perspective"},
        {"quote": "The void is not emptiness but readiness. The logos is not words but truth.", "theme": "mastery"},
        {"quote": "Control your perception. Accept your fate. Direct your action.", "theme": "control"},
        {"quote": "One strike, decisive. One thought, clear. One life, purposeful.", "theme": "focus"},
        {
            "quote": "The way of the warrior and the way of wisdom converge in disciplined action.",
            "theme": "discipline",
        },
        {"quote": "Flow like water around obstacles, but never lose your course to the sea.", "theme": "adaptability"},
        {"quote": "In stillness, prepare. In motion, commit fully. Hesitation is defeat.", "theme": "action"},
        {"quote": "The greatest victory requires no battle. The deepest wisdom requires few words.", "theme": "wisdom"},
        {"quote": "Train as if your life depends on it. Reflect as if you have eternity.", "theme": "balance"},
        {
            "quote": "Your fortress is within. Your sword is your will. Both require daily sharpening.",
            "theme": "discipline",
        },
        {
            "quote": "Accept what cannot be changed. Change what must be changed. Know the difference.",
            "theme": "control",
        },
        {"quote": "Honor is not given. It is forged through right action, day after day.", "theme": "virtue"},
        {
            "quote": "The sage-warrior walks alone yet serves all. Silent in victory, unmoved in defeat.",
            "theme": "resilience",
        },
        {"quote": "See reality clearly. Act without ego. This is the twofold way.", "theme": "clarity"},
        {
            "quote": "Each morning: practice gratitude. Each evening: practice review. Each moment: practice presence.",
            "theme": "practice",
        },
        {"quote": "Strategy without virtue is hollow. Virtue without action is mere theory.", "theme": "virtue"},
    ],
    "tactical_wisdom": [
        {
            "quote": "OODA the challenge: Observe, Orient, Decide, Act. Speed of decision defeats size of force.",
            "theme": "tactics",
        },
        {
            "quote": "In bounding overwatch, one advances while another covers. No movement without support.",
            "theme": "tactics",
        },
        {
            "quote": "The squad that adapts to terrain masters the battlefield. Code that adapts to context masters complexity.",
            "theme": "tactics",
        },
        {
            "quote": "Patrol formation mirrors team structure: lead scouts, flanks secure, rear guards against regression.",
            "theme": "tactics",
        },
        {
            "quote": "Fire and maneuver: suppress the urgent, advance on the important. Never advance without covering fire.",
            "theme": "tactics",
        },
        {
            "quote": "Establish rally points before contact. Know where to regroup when plans meet reality.",
            "theme": "tactics",
        },
        {
            "quote": "Recon by fire: probe with minimal force, observe response, adjust before committing main body.",
            "theme": "tactics",
        },
        {
            "quote": "The ambush succeeds through preparation. Cache responses for known patterns, react swiftly to unknowns.",
            "theme": "tactics",
        },
        {
            "quote": "Terrain analysis precedes movement. Map the codebase, identify key positions, plan routes of advance.",
            "theme": "tactics",
        },
        {
            "quote": "Sustainment wins campaigns: rotate rest, resupply energy, maintain communication lines.",
            "theme": "tactics",
        },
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
        "The Analects by Confucius",
        "The Book of Five Rings by Miyamoto Musashi",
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
        "The Analects by Confucius": "Collection of Confucius' sayings on ethics, politics, and personal conduct.",
        "The Book of Five Rings by Miyamoto Musashi": "Legendary swordsman's treatise on strategy, discipline, and the warrior's way of mastery.",
    },
    "rituals": {
        "morning_reflection": [
            "What virtues (wisdom, courage, justice, temperance) will you practice today?",
            "Anticipate one potential challenge today and plan your calm response.",
            "What is the most important thing you want to accomplish today?",
        ],
        "evening_review": [
            "What went well today? What could you improve?",
            "Name three things you're grateful for from the day.",
            "How did you demonstrate your values today?",
        ],
        "negative_visualization": [
            "Visualize losing something valuable (e.g., health or a possession). How would you adapt?",
            "Imagine your worst-case scenario today. How would you handle it with grace?",
        ],
        "voluntary_discomfort": [
            "Suggest a small challenge: Skip a comfort today (e.g., cold shower) and reflect on the mindset shift.",
            "Choose one luxury to do without today. Notice your reaction.",
        ],
        "memento_mori": [
            "Remember: You could leave life right now. What bold action will you take today to live fully?",
            "If today were your last, what would you prioritize?",
        ],
    },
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
            with open(db_file) as f:
                self.db = json.load(f)
        except FileNotFoundError:
            self.db = philosophy_db  # Fallback to default

        self.books = self.db.get("philosophy_books", philosophy_db["philosophy_books"])
        self.book_blurbs = self.db.get("book_blurbs", philosophy_db.get("book_blurbs", {}))

    def get_daily_prompt(self, ritual_type=None):
        """
        Get a random daily ritual prompt.

        Args:
            ritual_type (str): Specific ritual type or None for random

        Returns:
            str: Ritual prompt question
        """
        if not ritual_type:
            ritual_type = random.choice(list(self.db.get("rituals", {}).keys()))
        prompts = self.db["rituals"].get(ritual_type, [])
        return random.choice(prompts) if prompts else "No prompts available for this ritual."

    def get_quote(self, theme=None):
        """
        Get a random Stoic quote, optionally filtered by theme.

        Args:
            theme (str): Filter by theme (control, reaction, anxiety, etc.)

        Returns:
            dict: Quote with author, text, and theme
        """
        quotes = self.db.get("stoic_quotes", [])
        if theme:
            quotes = [q for q in quotes if q["theme"] == theme]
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

    def get_fusion_quote(self, theme=None):
        """
        Get Aurelius-Musashi fusion quote (warrior-sage wisdom).

        Args:
            theme: Optional filter (mastery, adaptability, discipline, etc.)

        Returns:
            dict: Fusion quote with theme
        """
        fusion = self.db.get("aurelius_musashi_fusion", philosophy_db.get("aurelius_musashi_fusion", []))
        if theme:
            fusion = [q for q in fusion if q.get("theme") == theme]
        if not fusion:
            return {"quote": "The path reveals itself through action.", "theme": "action"}
        return random.choice(fusion)

    def get_tactical_quote(self):
        """Get tactical wisdom quote (small unit tactics applied to dev)."""
        tactics = self.db.get("tactical_wisdom", philosophy_db.get("tactical_wisdom", []))
        if not tactics:
            return {"quote": "OODA: Observe, Orient, Decide, Act.", "theme": "tactics"}
        return random.choice(tactics)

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
        quotes = self.db.get("stoic_quotes", [])

        results = []
        for quote in quotes:
            # Search in quote text and author name
            if keyword_lower in quote.get("quote", "").lower() or keyword_lower in quote.get("author", "").lower():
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
        with open(REFLECTIONS_LOG, "a") as f:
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
                results.append({"title": book, "blurb": self.book_blurbs.get(book, "A classic work of philosophy.")})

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
                results.append({"title": book, "blurb": self.book_blurbs.get(book, "A classic work of philosophy.")})

        return results

    def get_all_books(self):
        """
        Get all philosophy books with blurbs.

        Returns:
            list: All books with blurbs
        """
        return [
            {"title": book, "blurb": self.book_blurbs.get(book, "A classic work of philosophy.")} for book in self.books
        ]
