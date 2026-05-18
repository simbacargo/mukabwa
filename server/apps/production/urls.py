from django.urls import path
from . import views

app_name = 'production'

urlpatterns = [
    # Full pages
    path('milk/', views.MilkLogView.as_view(), name='milk_log'),
    path('eggs/', views.EggLogView.as_view(), name='egg_log'),

    # HTMX partials
    path('htmx/milk/log/', views.htmx_log_milk, name='htmx_log_milk'),
    path('htmx/milk/<int:pk>/delete/', views.htmx_delete_milk, name='htmx_delete_milk'),
    path('htmx/milk/total/', views.htmx_milk_daily_total, name='htmx_milk_daily_total'),
    path('htmx/eggs/log/', views.htmx_log_egg, name='htmx_log_egg'),
]
