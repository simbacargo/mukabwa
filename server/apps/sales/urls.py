from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    path('', views.SaleListView.as_view(), name='sale_list'),
    path('add/', views.sale_create, name='sale_create'),
    path('<int:pk>/', views.SaleDetailView.as_view(), name='sale_detail'),
    path('<int:sale_pk>/items/add/', views.htmx_add_sale_item, name='htmx_add_sale_item'),
    path('<int:sale_pk>/total/', views.htmx_sale_total, name='htmx_sale_total'),
]
