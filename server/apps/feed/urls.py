from django.urls import path
from . import views

app_name = 'feed'

urlpatterns = [
    path('', views.FeedStockListView.as_view(), name='stock_list'),
    path('purchase/', views.FeedPurchaseListView.as_view(), name='purchase_list'),
    path('purchase/add/', views.feed_purchase_create, name='purchase_create'),
    path('consumption/', views.FeedConsumptionListView.as_view(), name='consumption_list'),
    path('consumption/log/', views.feed_consumption_create, name='consumption_create'),
]
