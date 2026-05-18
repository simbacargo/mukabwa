from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView

from . import views

router = DefaultRouter()

# Livestock
router.register(r'livestock/animals', views.AnimalViewSet, basename='animal')
router.register(r'livestock/lifecycle-events', views.LifecycleEventViewSet, basename='lifecycle-event')
router.register(r'livestock/vaccinations', views.VaccinationRecordViewSet, basename='vaccination')
router.register(r'livestock/medications', views.MedicationRecordViewSet, basename='medication')

# Production
router.register(r'production/milk', views.MilkProductionViewSet, basename='milk')
router.register(r'production/eggs', views.EggProductionViewSet, basename='egg')

# Feed
router.register(r'feed/stocks', views.FeedStockViewSet, basename='feed-stock')
router.register(r'feed/purchases', views.FeedPurchaseViewSet, basename='feed-purchase')
router.register(r'feed/consumption', views.FeedConsumptionViewSet, basename='feed-consumption')

# Staff
router.register(r'staff/members', views.StaffMemberViewSet, basename='staff-member')
router.register(r'staff/salary-payments', views.SalaryPaymentViewSet, basename='salary-payment')
router.register(r'staff/remittances', views.RemittanceViewSet, basename='remittance')

# Sales
router.register(r'sales/sales', views.SaleViewSet, basename='sale')
router.register(r'sales/items', views.SaleItemViewSet, basename='sale-item')

# Expenses
router.register(r'expenses/expenses', views.ExpenseViewSet, basename='expense')
router.register(r'expenses/purchases', views.GeneralPurchaseViewSet, basename='general-purchase')

# Vegetables
router.register(r'vegetables/crops', views.VegetableCropViewSet, basename='crop')
router.register(r'vegetables/activities', views.CropActivityViewSet, basename='crop-activity')
router.register(r'vegetables/inputs', views.CropInputPurchaseViewSet, basename='crop-input')

# Veterinary
router.register(r'veterinary/visits', views.VetVisitViewSet, basename='vet-visit')
router.register(r'veterinary/treatments', views.VetVisitAnimalViewSet, basename='treatment')

urlpatterns = [
    # JWT auth
    path('auth/login/', TokenObtainPairView.as_view(), name='api-token-obtain'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api-token-refresh'),
    path('auth/verify/', TokenVerifyView.as_view(), name='api-token-verify'),

    # Custom endpoints
    path('me/', views.me, name='api-me'),
    path('dashboard/', views.dashboard_stats, name='api-dashboard'),

    # Router-generated CRUD endpoints
    path('', include(router.urls)),
]
