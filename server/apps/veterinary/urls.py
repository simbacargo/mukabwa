from django.urls import path
from . import views

app_name = 'veterinary'

urlpatterns = [
    path('', views.VetVisitListView.as_view(), name='visit_list'),
    path('add/', views.vet_visit_create, name='visit_create'),
    path('<int:pk>/', views.VetVisitDetailView.as_view(), name='visit_detail'),
    path('<int:visit_pk>/treatment/add/', views.htmx_add_treatment, name='htmx_add_treatment'),
]
