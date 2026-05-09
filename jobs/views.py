from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Job, JobApplication
from .forms import JobForm, JobApplicationForm, JobSearchForm, ScheduleInterviewForm, RescheduleRequestForm
from .resume_analyzer import extract_text, analyze_resume


def home(request):
    recent_jobs = Job.objects.filter(is_active=True)[:6]
    total_jobs = Job.objects.filter(is_active=True).count()
    return render(request, 'home.html', {
        'recent_jobs': recent_jobs,
        'total_jobs': total_jobs,
    })


def job_list(request):
    jobs = Job.objects.filter(is_active=True)
    form = JobSearchForm(request.GET)
    applied_job_ids = []

    if request.user.is_authenticated:
        try:
            if request.user.profile.is_jobseeker():
                applied_job_ids = list(
                    JobApplication.objects.filter(user=request.user).values_list('job_id', flat=True)
                )
        except Exception:
            pass

    q = request.GET.get('q', '').strip()
    job_type = request.GET.get('job_type', '')
    experience = request.GET.get('experience', '')

    if q:
        jobs = jobs.filter(
            Q(title__icontains=q) |
            Q(company__icontains=q) |
            Q(location__icontains=q) |
            Q(description__icontains=q)
        )
    if job_type:
        jobs = jobs.filter(job_type=job_type)
    if experience:
        jobs = jobs.filter(experience=experience)

    return render(request, 'jobs/job_list.html', {
        'jobs': jobs,
        'form': form,
        'applied_job_ids': applied_job_ids,
        'total': jobs.count(),
    })


def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True)
    has_applied = False
    application = None

    if request.user.is_authenticated:
        try:
            application = JobApplication.objects.get(user=request.user, job=job)
            has_applied = True
        except JobApplication.DoesNotExist:
            pass

    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied,
        'application': application,
    })


@login_required
def post_job(request):
    if not request.user.profile.is_recruiter():
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('job_list')

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" posted successfully!')
            return redirect('my_jobs')
    else:
        form = JobForm()
    return render(request, 'jobs/post_job.html', {'form': form})


@login_required
def edit_job(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('my_jobs')
    else:
        form = JobForm(instance=job)
    return render(request, 'jobs/post_job.html', {'form': form, 'edit': True, 'job': job})


@login_required
def delete_job(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        job_title = job.title
        job.delete()
        messages.success(request, f'Job "{job_title}" deleted.')
        return redirect('my_jobs')
    return render(request, 'jobs/confirm_delete.html', {'job': job})


@login_required
def my_jobs(request):
    if not request.user.profile.is_recruiter():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    jobs = Job.objects.filter(recruiter=request.user).order_by('-created_at')
    return render(request, 'jobs/my_jobs.html', {'jobs': jobs})


@login_required
def apply_job(request, pk):
    if not request.user.profile.is_jobseeker():
        messages.error(request, 'Only job seekers can apply.')
        return redirect('job_detail', pk=pk)

    job = get_object_or_404(Job, pk=pk, is_active=True)

    if JobApplication.objects.filter(user=request.user, job=job).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.job = job
            application.save()
            messages.success(request, f'Successfully applied for "{job.title}"!')
            return redirect('applied_jobs')
    else:
        form = JobApplicationForm()

    return render(request, 'jobs/apply_job.html', {'job': job, 'form': form})


@login_required
def applied_jobs(request):
    if not request.user.profile.is_jobseeker():
        return redirect('dashboard')
    applications = JobApplication.objects.filter(user=request.user).select_related('job').order_by('-applied_at')
    return render(request, 'jobs/applied_jobs.html', {'applications': applications})


@login_required
def view_applicants(request, pk):
    if not request.user.profile.is_recruiter():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    applications = JobApplication.objects.filter(job=job).select_related('user', 'user__profile').order_by('-applied_at')
    return render(request, 'jobs/applicants.html', {'job': job, 'applications': applications})


@login_required
def update_application_status(request, pk):
    if not request.user.profile.is_recruiter():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    application = get_object_or_404(JobApplication, pk=pk, job__recruiter=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['pending', 'reviewing', 'accepted', 'rejected', 'shortlisted', 'interview_confirmed', 'reschedule_requested']:
            application.status = new_status
            application.save()
            messages.success(request, f'Application status updated to "{new_status}".')
    return redirect('view_applicants', pk=application.job.pk)

@login_required
def schedule_interview(request, pk):
    if not request.user.profile.is_recruiter():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    application = get_object_or_404(JobApplication, pk=pk, job__recruiter=request.user)
    
    if request.method == 'POST':
        form = ScheduleInterviewForm(request.POST, instance=application)
        if form.is_valid():
            app = form.save(commit=False)
            app.status = 'shortlisted'
            app.jobseeker_reply = ''  # Clear any previous reschedule reply
            app.save()

            # Send email notification to jobseeker
            if app.user.email:
                try:
                    from django.core.mail import send_mail
                    from django.conf import settings
                    
                    subject = f'📅 Interview Scheduled — {app.job.title} at {app.job.company}'
                    message = (
                        f'Hi {app.user.first_name or app.user.username},\n\n'
                        f'Great news! You have been shortlisted for the position of '
                        f'"{app.job.title}" at {app.job.company}.\n\n'
                        f'📅 Date: {app.interview_date}\n'
                        f'⏰ Time: {app.interview_time}\n'
                        f'📍 Location: {app.interview_location}\n'
                    )
                    if app.message:
                        message += f'\n💬 Message from recruiter:\n{app.message}\n'
                    
                    message += (
                        f'\nPlease login to your JobPortal account to confirm or reschedule:\n'
                        f'{request.build_absolute_uri("/jobs/applied/")}\n\n'
                        f'Good luck!\n'
                        f'— JobPortal Team'
                    )
                    
                    send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [app.user.email],
                        fail_silently=True,
                    )
                except Exception:
                    pass  # Don't break the flow if email fails

            messages.success(request, f'Interview scheduled for {app.user.username}!')
            return redirect('view_applicants', pk=application.job.pk)
    else:
        form = ScheduleInterviewForm(instance=application)
        
    return render(request, 'jobs/schedule_interview.html', {'form': form, 'application': application})

@login_required
def confirm_interview(request, pk):
    if not request.user.profile.is_jobseeker():
        return redirect('dashboard')
        
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    
    if request.method == 'POST':
        application.status = 'interview_confirmed'
        application.jobseeker_reply = ''
        application.save()
        messages.success(request, 'Interview confirmed successfully!')
        
    return redirect('dashboard')

@login_required
def request_reschedule(request, pk):
    if not request.user.profile.is_jobseeker():
        return redirect('dashboard')
        
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = RescheduleRequestForm(request.POST, instance=application)
        if form.is_valid():
            app = form.save(commit=False)
            app.status = 'reschedule_requested'
            app.save()
            messages.success(request, 'Reschedule request sent to the recruiter.')
            
    return redirect('dashboard')


@login_required
def resume_checker(request):
    if not request.user.profile.is_jobseeker():
        messages.error(request, 'This feature is only available for job seekers.')
        return redirect('dashboard')

    result = None
    error = None

    if request.method == 'POST' and request.FILES.get('resume'):
        uploaded = request.FILES['resume']
        name = uploaded.name.lower()

        # Validate file type
        allowed = ['.pdf', '.docx', '.txt']
        if not any(name.endswith(ext) for ext in allowed):
            error = 'Unsupported file format. Please upload a PDF, DOCX, or TXT file.'
        elif uploaded.size > 5 * 1024 * 1024:  # 5MB limit
            error = 'File too large. Maximum file size is 5 MB.'
        else:
            text = extract_text(uploaded)
            if text:
                result = analyze_resume(text)
            else:
                error = 'Could not extract text from this file. The file may be image-based or corrupted. Try a different format.'

    return render(request, 'jobs/resume_checker.html', {
        'result': result,
        'error': error,
    })
