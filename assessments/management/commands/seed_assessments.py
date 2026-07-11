"""
MODULE 15: Skill Assessment System — sample data seeder

Run: python manage.py seed_assessments

Populates one assessment per category (Python, Java, DBMS, Aptitude) with
5 sample MCQ questions each, so the feature has something to test against
out of the box instead of an empty admin table.
"""

from django.core.management.base import BaseCommand
from assessments.models import SkillAssessment, Question

SAMPLE_DATA = {
    SkillAssessment.Category.PYTHON: {
        "title": "Python Fundamentals",
        "description": "Core Python syntax, data types, and basic concepts.",
        "questions": [
            ("What does the 'len()' function return for a list?", "Its memory address", "The number of elements", "The data type", "The first element", "B"),
            ("Which keyword defines a function in Python?", "func", "def", "function", "lambda", "B"),
            ("What is the output of `type([])` in Python?", "<class 'list'>", "<class 'dict'>", "<class 'tuple'>", "<class 'set'>", "A"),
            ("Which method adds an item to the end of a list?", "add()", "append()", "insert()", "push()", "B"),
            ("What does 'PEP 8' refer to?", "A Python library", "A style guide", "A testing framework", "A package manager", "B"),
        ],
    },
    SkillAssessment.Category.JAVA: {
        "title": "Java Basics",
        "description": "Core Java syntax and object-oriented concepts.",
        "questions": [
            ("Which keyword is used to inherit a class in Java?", "implements", "extends", "inherits", "super", "B"),
            ("What is the default value of a boolean in Java?", "true", "false", "null", "0", "B"),
            ("Which method is the entry point of a Java application?", "start()", "run()", "main()", "init()", "C"),
            ("Java is platform independent because of the:", "JDK", "JVM", "IDE", "Compiler", "B"),
            ("Which collection does NOT allow duplicate elements?", "ArrayList", "LinkedList", "HashSet", "Vector", "C"),
        ],
    },
    SkillAssessment.Category.DBMS: {
        "title": "Database Management Systems",
        "description": "SQL, normalization, and relational database concepts.",
        "questions": [
            ("Which SQL clause is used to filter rows?", "SELECT", "WHERE", "ORDER BY", "GROUP BY", "B"),
            ("What does 'ACID' stand for in transactions?", "A property of joins", "Atomicity, Consistency, Isolation, Durability", "A type of index", "A normalization form", "B"),
            ("Which key uniquely identifies a row in a table?", "Foreign Key", "Primary Key", "Candidate Key", "Composite Key", "B"),
            ("Which JOIN returns all rows from both tables?", "INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL OUTER JOIN", "D"),
            ("Normalization primarily helps reduce:", "Query speed", "Data redundancy", "Table count", "Index size", "B"),
        ],
    },
    SkillAssessment.Category.APTITUDE: {
        "title": "General Aptitude",
        "description": "Quantitative and logical reasoning basics.",
        "questions": [
            ("If a train travels 60 km in 1.5 hours, its speed is:", "30 km/h", "40 km/h", "45 km/h", "90 km/h", "B"),
            ("What is 15% of 200?", "20", "25", "30", "35", "C"),
            ("Find the next number: 2, 4, 8, 16, ?", "18", "24", "32", "30", "C"),
            ("A is twice as old as B. If B is 12, how old is A?", "6", "18", "24", "30", "C"),
            ("If 5 workers finish a job in 10 days, 10 workers finish it in:", "20 days", "10 days", "5 days", "15 days", "C"),
        ],
    },
}


class Command(BaseCommand):
    help = "Seeds sample skill assessments and questions (Python, Java, DBMS, Aptitude)."

    def handle(self, *args, **options):
        for category, data in SAMPLE_DATA.items():
            assessment, created = SkillAssessment.objects.get_or_create(
                category=category,
                title=data["title"],
                defaults={"description": data["description"], "duration_minutes": 15, "passing_score_percent": 50},
            )
            if not created and assessment.questions.exists():
                self.stdout.write(f"Skipping {assessment.title} — already has questions.")
                continue

            for text, a, b, c, d, correct in data["questions"]:
                Question.objects.get_or_create(
                    assessment=assessment, text=text,
                    defaults={"option_a": a, "option_b": b, "option_c": c, "option_d": d, "correct_option": correct},
                )
            self.stdout.write(self.style.SUCCESS(f"Seeded '{assessment.title}' with {len(data['questions'])} questions."))
