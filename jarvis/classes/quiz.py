"""
Interactive coding quiz for Python concepts.

Tests knowledge of decorators, generators, context managers,
lambda functions, list comprehensions, and more.
"""

import json
import random


class CodingQuiz:
    """
    Interactive coding quiz for Python concepts.

    Tests knowledge of decorators, generators, context managers,
    lambda functions, list comprehensions, and more.
    """

    def __init__(self):
        """Initialize quiz with Python questions."""
        self.questions = [
            {
                "question": "What is a Python decorator?",
                "options": [
                    "A: A function that modifies another function",
                    "B: A loop construct",
                    "C: A data type",
                    "D: A file handler",
                ],
                "answer": "A",
            },
            {
                "question": "What does a generator in Python do?",
                "options": [
                    "A: Yields values one by one to save memory",
                    "B: Generates random numbers",
                    "C: Creates lists",
                    "D: Handles exceptions",
                ],
                "answer": "A",
            },
            {
                "question": "What is a context manager used for?",
                "options": [
                    "A: Managing resources like files with 'with' statement",
                    "B: Storing key-value pairs",
                    "C: Sorting data",
                    "D: Importing modules",
                ],
                "answer": "A",
            },
            {
                "question": "What is a lambda function?",
                "options": [
                    "A: An anonymous inline function",
                    "B: A recursive function",
                    "C: A class method",
                    "D: A loop iterator",
                ],
                "answer": "A",
            },
            {
                "question": "What are list comprehensions?",
                "options": [
                    "A: Concise way to create lists from iterables",
                    "B: Error handling blocks",
                    "C: Function definitions",
                    "D: String formatting",
                ],
                "answer": "A",
            },
        ]
        self.score = 0

    def run_quiz(self, num_questions=5):
        """
        Run interactive coding quiz.

        Args:
            num_questions (int): Number of questions to ask (default 5)

        Returns:
            str: Final score message
        """
        self.score = 0  # Reset score
        random.shuffle(self.questions)

        result = "🎓 Coding Quiz Started!\n\n"

        for i, q in enumerate(self.questions[:num_questions], 1):
            result += f"Question {i}: {q['question']}\n"
            for opt in q["options"]:
                result += f"  {opt}\n"
            result += "\n"

        result += "💡 To answer, type: quiz answer A (or B/C/D)\n"
        result += f"Quiz loaded with {num_questions} questions. Answer them one by one!"

        return result

    def check_answer(self, question_num, user_answer):
        """
        Check if answer is correct.

        Args:
            question_num (int): Question number (1-indexed)
            user_answer (str): User's answer (A/B/C/D)

        Returns:
            str: Feedback message
        """
        if question_num < 1 or question_num > len(self.questions):
            return "Invalid question number."

        q = self.questions[question_num - 1]
        user_answer = user_answer.upper()

        if user_answer == q["answer"]:
            self.score += 1
            return f"✅ Correct! Score: {self.score}"
        else:
            return f"❌ Wrong. Correct answer is {q['answer']}. Score: {self.score}"

    def save_to_json(self):
        """Save quiz questions to JSON file."""
        with open("coding_quiz.json", "w") as f:
            json.dump(self.questions, f, indent=2)
        return "Quiz saved to coding_quiz.json"
