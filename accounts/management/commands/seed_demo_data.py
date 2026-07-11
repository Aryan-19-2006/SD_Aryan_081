"""
Demo data seeder — populates careersync with realistic-looking data across
every module so the app doesn't look empty on first run.

Run: python manage.py seed_demo_data
Safe to re-run — users are keyed by email via get_or_create, and
many-to-many-ish rows (applications, saved jobs, reviews) skip pairs that
already exist rather than erroring on unique constraints.

All seeded accounts share the password below so you can log in as any of
them immediately.
"""

import random
from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import IntegrityError, transaction
from django.utils import timezone

from accounts.models import User, RecruiterProfile
from jobs.models import Job
from applications.models import Application

DEMO_PASSWORD = "DemoPass123!"

# ---------------------------------------------------------------------------
# Data pools (kept dependency-free — no Faker — so this runs with nothing
# beyond what's already in requirements.txt)
# ---------------------------------------------------------------------------
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Reyansh", "Krishna", "Ishaan",
    "Rohan", "Kabir", "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra",
    "Aarohi", "Anika", "Riya", "Sara", "James", "Olivia", "Liam", "Emma",
    "Noah", "Ava", "Ethan", "Sophia", "Mason", "Isabella",
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy", "Iyer",
    "Nair", "Rao", "Mehta", "Joshi", "Chopra", "Malhotra", "Kapoor", "Bansal",
    "Smith", "Johnson", "Brown", "Williams", "Taylor", "Anderson",
]
COMPANY_NAMES = [
    "TechNova Solutions", "PixelForge Studios", "CloudSprint Systems", "DataWave Analytics",
    "BrightPath Consulting", "NextGen Softworks", "BlueCrest Technologies", "Skyline Innovations",
    "QuantumEdge Labs", "GreenField Digital", "Northstar IT Services", "Velocity Apps",
    "Silverline Networks", "Evergreen Software", "Ironclad Cyber", "Orbit Interactive",
    "Cascade Analytics", "Summit Cloud Co.", "Pinnacle Data Systems", "Horizon Web Studio",
]
CITIES = [
    "Lucknow, India", "Bengaluru, India", "Hyderabad, India", "Pune, India",
    "Noida, India", "Gurugram, India", "Mumbai, India", "Chennai, India",
    "Remote", "Remote", "Kolkata, India", "Ahmedabad, India", "Jaipur, India",
]
SKILL_POOL = [
    "Python", "Django", "JavaScript", "React", "Node.js", "SQL", "MySQL", "PostgreSQL",
    "MongoDB", "Git", "Docker", "AWS", "REST API", "HTML", "CSS", "Bootstrap",
    "Java", "C++", "Machine Learning", "Data Analysis", "Pandas", "TensorFlow",
    "Linux", "Agile", "Communication", "Leadership", "Problem Solving",
]
EDUCATION_POOL = [
    "B.Tech in Computer Science, SRCEM Lucknow, 2022-2026",
    "B.Tech in Information Technology, AKTU, 2021-2025",
    "M.Tech in Computer Science, IIT Delhi, 2023-2025",
    "B.Sc in Computer Applications, Delhi University, 2020-2023",
    "MBA in IT Management, IIM Bangalore, 2022-2024",
    "B.E. in Electronics & Communication, VTU, 2021-2025",
]
JOB_TITLES_BY_CATEGORY = {
    Job.Category.SOFTWARE: [
        "Backend Developer", "Frontend Engineer", "Full Stack Developer", "Software Engineer",
        "Django Developer", "React Developer", "DevOps Engineer", "Mobile App Developer",
    ],
    Job.Category.DATA: [
        "Data Analyst", "Data Scientist", "Machine Learning Engineer", "BI Analyst",
        "Data Engineer",
    ],
    Job.Category.DESIGN: ["UI/UX Designer", "Product Designer", "Graphic Designer"],
    Job.Category.MARKETING: ["Digital Marketing Executive", "SEO Specialist", "Content Strategist"],
    Job.Category.SALES: ["Sales Executive", "Business Development Associate", "Account Manager"],
    Job.Category.OPERATIONS: ["Operations Analyst", "Project Coordinator", "Process Associate"],
    Job.Category.HR: ["HR Executive", "Talent Acquisition Specialist", "HR Generalist"],
    Job.Category.FINANCE: ["Financial Analyst", "Accounts Executive", "Finance Associate"],
    Job.Category.OTHER: ["Customer Support Executive", "Technical Writer", "QA Tester"],
}
REVIEW_TEXTS = [
    "Great work culture and supportive management.",
    "Learned a lot during my time here, would recommend.",
    "Interview process was smooth and transparent.",
    "Decent pay, but growth opportunities could be better.",
    "Excellent onboarding experience and friendly team.",
    "Work-life balance needs improvement, otherwise solid company.",
    "Management is approachable and genuinely cares about employees.",
    "",  # some reviews have no written comment
]

# Tiny hand-built valid PDF (no reportlab dependency needed for this)
MINIMAL_PDF_BYTES = (
    b"%PDF-1.1\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
    b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\n"
    b"trailer<</Size 4/Root 1 0 R>>\n%%EOF"
)

# Counts — tweak here if you want more/less demo data
# (recruiters + job seekers + jobs alone lands around 115-135 total)
NUM_RECRUITERS = 25
NUM_JOB_SEEKERS = 50
JOBS_PER_VERIFIED_RECRUITER = (2, 4)   # random.randint range
APPLICATIONS_PER_SEEKER = (2, 5)
SAVED_JOBS_PER_SEEKER = (0, 3)
CERTIFICATES_PER_SEEKER = (0, 2)


class Command(BaseCommand):
    help = "Seeds careersync with demo recruiters, job seekers, jobs, applications, and more."

    def handle(self, *args, **options):
        random.seed(42)  # reproducible output across re-runs

        self.stdout.write("Seeding recruiters...")
        recruiters = self._seed_recruiters()

        self.stdout.write("Seeding job seekers...")
        job_seekers = self._seed_job_seekers()

        self.stdout.write("Seeding jobs...")
        jobs = self._seed_jobs(recruiters)

        self.stdout.write("Seeding applications...")
        applications = self._seed_applications(job_seekers, jobs)

        self.stdout.write("Backdating some hiring history (for Analytics charts)...")
        self._backdate_selected_applications(applications)

        self.stdout.write("Seeding saved jobs...")
        saved_count = self._seed_saved_jobs(job_seekers, jobs)

        self.stdout.write("Seeding company reviews...")
        review_count = self._seed_reviews(job_seekers, recruiters)

        self.stdout.write("Seeding certificates...")
        cert_count = self._seed_certificates(job_seekers)

        self.stdout.write(self.style.SUCCESS(
            f"\nDone!\n"
            f"  Recruiters:     {len(recruiters)}\n"
            f"  Job seekers:    {len(job_seekers)}\n"
            f"  Jobs:           {len(jobs)}\n"
            f"  Applications:   {len(applications)}\n"
            f"  Saved jobs:     {saved_count}\n"
            f"  Company reviews:{review_count}\n"
            f"  Certificates:   {cert_count}\n"
            f"\nAll seeded accounts use the password: {DEMO_PASSWORD}\n"
            f"Example logins: recruiter1@demo.careersync.local, seeker1@demo.careersync.local\n"
        ))

    # -----------------------------------------------------------------
    def _seed_recruiters(self):
        recruiters = []
        # Weighted so most recruiters CAN post jobs, but a realistic slice
        # sit in other verification states for testing Module 17's panel.
        status_weights = (
            [RecruiterProfile.VerificationStatus.VERIFIED] * 12
            + [RecruiterProfile.VerificationStatus.PENDING] * 4
            + [RecruiterProfile.VerificationStatus.REJECTED] * 2
            + [RecruiterProfile.VerificationStatus.SUSPENDED] * 2
        )

        for i in range(1, NUM_RECRUITERS + 1):
            email = f"recruiter{i}@demo.careersync.local"
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            company = COMPANY_NAMES[(i - 1) % len(COMPANY_NAMES)]

            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email,
                    "first_name": first,
                    "last_name": last,
                    "role": User.Role.RECRUITER,
                    "phone": f"9{random.randint(100000000, 999999999)}",
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()

            profile = user.recruiter_profile
            profile.company_name = company
            profile.company_website = f"https://{company.lower().replace(' ', '').replace('.', '')}.example.com"
            profile.company_description = f"{company} is a growing team building great products."
            profile.designation = random.choice(["HR Manager", "Talent Lead", "Founder", "Recruiter"])
            profile.verification_status = random.choice(status_weights)
            profile.save()

            recruiters.append(user)
        return recruiters

    def _seed_job_seekers(self):
        seekers = []
        for i in range(1, NUM_JOB_SEEKERS + 1):
            email = f"seeker{i}@demo.careersync.local"
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)

            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email,
                    "first_name": first,
                    "last_name": last,
                    "role": User.Role.JOB_SEEKER,
                    "phone": f"8{random.randint(100000000, 999999999)}",
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()

            profile = user.jobseeker_profile
            profile.location = random.choice(CITIES)
            profile.skills = ", ".join(random.sample(SKILL_POOL, k=random.randint(4, 8)))
            profile.education = random.choice(EDUCATION_POOL)
            profile.experience_years = round(random.uniform(0, 6), 1)
            profile.bio = "Motivated professional looking for the next opportunity to grow."
            profile.save()

            seekers.append(user)
        return seekers

    def _seed_jobs(self, recruiters):
        jobs = []
        verified_recruiters = [
            r for r in recruiters
            if r.recruiter_profile.verification_status == RecruiterProfile.VerificationStatus.VERIFIED
        ]
        today = timezone.localdate()

        for recruiter in verified_recruiters:
            num_jobs = random.randint(*JOBS_PER_VERIFIED_RECRUITER)
            for _ in range(num_jobs):
                category = random.choice(list(JOB_TITLES_BY_CATEGORY.keys()))
                title = random.choice(JOB_TITLES_BY_CATEGORY[category])
                job_type = random.choice(list(Job.JobType.values))
                salary_min = random.choice([300000, 400000, 500000, 600000, 800000, 1000000])
                salary_max = salary_min + random.choice([200000, 300000, 500000])

                job = Job.objects.create(
                    recruiter=recruiter,
                    title=title,
                    description=(
                        f"We are looking for a talented {title} to join {recruiter.recruiter_profile.company_name}. "
                        f"You'll work on real-world products with a supportive, fast-moving team."
                    ),
                    requirements=", ".join(random.sample(SKILL_POOL, k=random.randint(3, 6))),
                    location=random.choice(CITIES),
                    job_type=job_type,
                    category=category,
                    salary_min=salary_min,
                    salary_max=salary_max,
                    vacancies=random.randint(1, 5),
                    expiration_date=today + timedelta(days=random.randint(15, 75)),
                    is_active=True,
                )
                jobs.append(job)
        return jobs

    def _seed_applications(self, job_seekers, jobs):
        if not jobs:
            return []

        applications = []
        status_weights = (
            [Application.Status.APPLIED] * 8
            + [Application.Status.SHORTLISTED] * 5
            + [Application.Status.SELECTED] * 3
            + [Application.Status.REJECTED] * 3
            + [Application.Status.WITHDRAWN] * 1
        )

        for seeker in job_seekers:
            num_apps = random.randint(*APPLICATIONS_PER_SEEKER)
            target_jobs = random.sample(jobs, k=min(num_apps, len(jobs)))
            for job in target_jobs:
                try:
                    with transaction.atomic():
                        application = Application.objects.create(
                            job=job,
                            applicant=seeker,
                            status=random.choice(status_weights),
                        )
                    applications.append(application)
                except IntegrityError:
                    continue  # duplicate (job, seeker) pair — skip, already applied
        return applications

    def _backdate_selected_applications(self, applications):
        """
        Spreads SELECTED applications' updated_at across the last 6 months so
        Module 19's hiring-trend chart has more than a single flat spike.
        QuerySet.update() bypasses auto_now, so this is the only way to
        backdate without disabling the field's auto behavior.
        """
        selected = [a for a in applications if a.status == Application.Status.SELECTED]
        now = timezone.now()
        for application in selected:
            days_ago = random.randint(0, 180)
            Application.objects.filter(pk=application.pk).update(
                updated_at=now - timedelta(days=days_ago)
            )

    def _seed_saved_jobs(self, job_seekers, jobs):
        from savedjobs.models import SavedJob
        if not jobs:
            return 0

        count = 0
        for seeker in job_seekers:
            num_saves = random.randint(*SAVED_JOBS_PER_SEEKER)
            for job in random.sample(jobs, k=min(num_saves, len(jobs))):
                _, created = SavedJob.objects.get_or_create(user=seeker, job=job)
                if created:
                    count += 1
        return count

    def _seed_reviews(self, job_seekers, recruiters):
        from reviews.models import CompanyReview
        count = 0
        reviewer_pool = random.sample(job_seekers, k=min(25, len(job_seekers)))
        for seeker in reviewer_pool:
            recruiter = random.choice(recruiters)
            _, created = CompanyReview.objects.get_or_create(
                recruiter=recruiter, reviewer=seeker,
                defaults={
                    "rating": random.randint(2, 5),
                    "review_text": random.choice(REVIEW_TEXTS),
                },
            )
            if created:
                count += 1
        return count

    def _seed_certificates(self, job_seekers):
        from certificates.models import Certificate
        count = 0
        cert_titles = [
            "AWS Certified Cloud Practitioner", "Python for Data Science",
            "Full Stack Web Development", "Google Analytics Certified",
            "Django Advanced Certification", "SQL for Data Analysis",
        ]
        for seeker in job_seekers:
            num_certs = random.randint(*CERTIFICATES_PER_SEEKER)
            for _ in range(num_certs):
                title = random.choice(cert_titles)
                cert = Certificate(
                    user=seeker,
                    title=title,
                    issuing_organization=random.choice(["Coursera", "Udemy", "Google", "AWS", "SRCEM"]),
                    issue_date=timezone.localdate() - timedelta(days=random.randint(30, 900)),
                )
                cert.file.save(f"{title.replace(' ', '_')}.pdf", ContentFile(MINIMAL_PDF_BYTES), save=True)
                count += 1
        return count
