from django.urls import path
from . import views

app_name = 'vegetables'

urlpatterns = [
    path('', views.CropListView.as_view(), name='crop_list'),
    path('add/', views.crop_create, name='crop_create'),
    path('<int:pk>/', views.CropDetailView.as_view(), name='crop_detail'),
    path('<int:pk>/edit/', views.crop_edit, name='crop_edit'),
    path('<int:crop_pk>/activity/add/', views.htmx_add_activity, name='htmx_add_activity'),
    path('<int:crop_pk>/input/add/', views.htmx_add_input, name='htmx_add_input'),
]
