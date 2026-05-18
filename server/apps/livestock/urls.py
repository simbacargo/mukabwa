from django.urls import path
from . import views

app_name = 'livestock'

urlpatterns = [
    # Full pages
    path('', views.AnimalListView.as_view(), name='animal_list'),
    path('add/', views.animal_create, name='animal_create'),
    path('<int:pk>/', views.AnimalDetailView.as_view(), name='animal_detail'),
    path('<int:pk>/edit/', views.animal_edit, name='animal_edit'),
    path('<int:animal_pk>/vaccinate/', views.vaccination_create, name='vaccination_create'),
    path('<int:animal_pk>/medicate/', views.medication_create, name='medication_create'),

    # HTMX partials
    path('htmx/birth/', views.htmx_quick_birth, name='htmx_quick_birth'),
    path('htmx/mortality/', views.htmx_log_mortality, name='htmx_log_mortality'),
    path('htmx/ear-tag-alerts/', views.htmx_ear_tag_alerts, name='htmx_ear_tag_alerts'),
    path('htmx/livestock-stats/', views.htmx_livestock_stats, name='htmx_livestock_stats'),
]
