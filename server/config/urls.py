from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
    path('livestock/', include('apps.livestock.urls', namespace='livestock')),
    path('production/', include('apps.production.urls', namespace='production')),
    path('feed/', include('apps.feed.urls', namespace='feed')),
    path('staff/', include('apps.staff.urls', namespace='staff')),
    path('sales/', include('apps.sales.urls', namespace='sales')),
    path('expenses/', include('apps.expenses.urls', namespace='expenses')),
    path('vegetables/', include('apps.vegetables.urls', namespace='vegetables')),
    path('veterinary/', include('apps.veterinary.urls', namespace='veterinary')),
    path('api/v1/', include('apps.api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
