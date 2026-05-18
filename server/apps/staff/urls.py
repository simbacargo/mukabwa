from django.urls import path
from . import views

app_name = 'staff'

urlpatterns = [
    path('', views.StaffListView.as_view(), name='staff_list'),
    path('add/', views.staff_create, name='staff_create'),
    path('<int:pk>/', views.StaffDetailView.as_view(), name='staff_detail'),
    path('<int:pk>/edit/', views.staff_edit, name='staff_edit'),
    path('salary/pay/', views.salary_payment_create, name='salary_payment_create'),
    path('remittances/', views.RemittanceListView.as_view(), name='remittance_list'),
    path('remittances/add/', views.remittance_create, name='remittance_create'),
]
