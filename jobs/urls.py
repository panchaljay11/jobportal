from django.urls import path
from . import views

urlpatterns = [
    path('', views.job_list, name='job_list'),
    path('<int:pk>/', views.job_detail, name='job_detail'),
    path('post/', views.post_job, name='post_job'),
    path('<int:pk>/edit/', views.edit_job, name='edit_job'),
    path('<int:pk>/delete/', views.delete_job, name='delete_job'),
    path('my-jobs/', views.my_jobs, name='my_jobs'),
    path('<int:pk>/apply/', views.apply_job, name='apply_job'),
    path('applied/', views.applied_jobs, name='applied_jobs'),
    path('<int:pk>/applicants/', views.view_applicants, name='view_applicants'),
    path('application/<int:pk>/status/', views.update_application_status, name='update_status'),
    path('application/<int:pk>/schedule/', views.schedule_interview, name='schedule_interview'),
    path('application/<int:pk>/confirm/', views.confirm_interview, name='confirm_interview'),
    path('application/<int:pk>/reschedule/', views.request_reschedule, name='request_reschedule'),
    path('resume-checker/', views.resume_checker, name='resume_checker'),
]
