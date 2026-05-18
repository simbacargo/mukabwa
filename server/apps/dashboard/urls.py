from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('htmx/stats/', views.htmx_dashboard_stats, name='htmx_stats'),
    path('htmx/ear-tags/', views.htmx_ear_tag_summary, name='htmx_ear_tags'),
]
