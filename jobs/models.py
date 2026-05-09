from django.db import models
from django.contrib.auth.models import User


class Job(models.Model):
    JOB_TYPE_CHOICES = (
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
    )

    EXPERIENCE_CHOICES = (
        ('fresher', 'Fresher (0-1 years)'),
        ('junior', 'Junior (1-3 years)'),
        ('mid', 'Mid Level (3-5 years)'),
        ('senior', 'Senior (5+ years)'),
    )

    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    salary = models.CharField(max_length=100, blank=True, help_text='e.g. ₹3-6 LPA or ₹50,000/month')
    description = models.TextField()
    requirements = models.TextField(blank=True, help_text='List skills/requirements, one per line')
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    experience = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='fresher')
    recruiter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deadline = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} at {self.company}"

    def get_requirements_list(self):
        if self.requirements:
            return [r.strip() for r in self.requirements.split('\n') if r.strip()]
        return []

    def total_applications(self):
        return self.applications.count()


class JobApplication(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('reviewing', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('interview_confirmed', 'Interview Confirmed'),
        ('reschedule_requested', 'Reschedule Requested'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True, help_text='Why do you want this job?')
    
    # Interview Scheduling Fields
    message = models.TextField(blank=True, null=True)
    interview_date = models.DateField(blank=True, null=True)
    interview_time = models.TimeField(blank=True, null=True)
    interview_location = models.CharField(max_length=255, blank=True, null=True)
    jobseeker_reply = models.TextField(blank=True, null=True)

    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'job')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.user.username} → {self.job.title}"

    def get_status_color(self):
        colors = {
            'pending': 'warning',
            'reviewing': 'info',
            'shortlisted': 'primary',
            'interview_confirmed': 'success',
            'reschedule_requested': 'warning',
            'accepted': 'success',
            'rejected': 'danger',
        }
        return colors.get(self.status, 'secondary')
