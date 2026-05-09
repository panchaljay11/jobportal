from django import forms
from .models import Job, JobApplication


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'company', 'location', 'salary', 'job_type', 'experience',
                  'description', 'requirements', 'deadline', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Python Developer'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company Name'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Ahmedabad, Gujarat'}),
            'salary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. ₹3-6 LPA'}),
            'job_type': forms.Select(attrs={'class': 'form-select'}),
            'experience': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5,
                                                  'placeholder': 'Describe the role, responsibilities...'}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 4,
                                                   'placeholder': 'Python\nDjango\nSQL\nGit'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['cover_letter']
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Tell the recruiter why you are a great fit for this role...',
            }),
        }


class JobSearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control form-control-lg',
        'placeholder': '🔍 Search jobs by title, company, or location...',
    }))
    job_type = forms.ChoiceField(required=False, choices=[('', 'All Types')] + list(Job.JOB_TYPE_CHOICES),
                                  widget=forms.Select(attrs={'class': 'form-select'}))
    experience = forms.ChoiceField(required=False,
                                    choices=[('', 'All Levels')] + list(Job.EXPERIENCE_CHOICES),
                                    widget=forms.Select(attrs={'class': 'form-select'}))

class ScheduleInterviewForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['interview_date', 'interview_time', 'interview_location', 'message']
        widgets = {
            'interview_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'interview_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'interview_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Google Meet Link or Office Address'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Additional instructions for the candidate...'}),
        }

class RescheduleRequestForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['jobseeker_reply']
        widgets = {
            'jobseeker_reply': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Please provide your available dates and times...'}),
        }

