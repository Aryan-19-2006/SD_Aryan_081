"""
MODULE 15: Skill Assessment System — models

Tables created here:
    - SkillAssessment  (spec table)
    - AssessmentResult (spec table)
    - Question         (implementation detail — a quiz needs content to
      test against; kept as simple single-table MCQ (4 options, one
      correct) rather than a separate Choice table, since options are
      always exactly 4 and never reused across questions)

Design notes:
    - Ranking (spec feature) is NOT a stored field — it's computed on read
      by ordering AssessmentResult by score within an assessment. A stored
      rank would go stale the moment a new result comes in.
"""

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class SkillAssessment(models.Model):
    class Category(models.TextChoices):
        PYTHON = "PYTHON", "Python"
        JAVA = "JAVA", "Java"
        DBMS = "DBMS", "DBMS"
        APTITUDE = "APTITUDE", "Aptitude"

    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=15)
    passing_score_percent = models.PositiveIntegerField(default=50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "skill_assessment"
        ordering = ["category", "title"]

    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"

    @property
    def total_questions(self):
        return self.questions.count()


class Question(models.Model):
    class Option(models.TextChoices):
        A = "A", "A"
        B = "B", "B"
        C = "C", "C"
        D = "D", "D"

    assessment = models.ForeignKey(
        SkillAssessment, on_delete=models.CASCADE, related_name="questions"
    )
    text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_option = models.CharField(max_length=1, choices=Option.choices)

    class Meta:
        db_table = "assessment_question"
        ordering = ["id"]

    def __str__(self):
        return self.text[:60]

    @property
    def options(self):
        return [
            (self.Option.A, self.option_a),
            (self.Option.B, self.option_b),
            (self.Option.C, self.option_c),
            (self.Option.D, self.option_d),
        ]


class AssessmentResult(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assessment_results",
        limit_choices_to={"role": "JOB_SEEKER"},
    )
    assessment = models.ForeignKey(
        SkillAssessment, on_delete=models.CASCADE, related_name="results"
    )
    correct_answers = models.PositiveIntegerField()
    total_questions = models.PositiveIntegerField()
    score_percent = models.DecimalField(
        max_digits=5, decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    taken_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "assessment_result"
        ordering = ["-score_percent", "taken_at"]
        indexes = [models.Index(fields=["assessment", "-score_percent"])]

    def __str__(self):
        return f"{self.user.email} — {self.assessment.title}: {self.score_percent}%"

    @property
    def passed(self):
        return self.score_percent >= self.assessment.passing_score_percent
