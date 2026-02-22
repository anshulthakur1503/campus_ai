"""
URL configuration for Food Order app.
"""

from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    MenuItemViewSet, BreakTimeSlotViewSet, OrderViewSet, DemandTrackerViewSet,
    menu_view, place_order, order_detail, order_history, demand_analytics
)

app_name = 'food_order'

# API Router
router = DefaultRouter()
router.register(r'menu', MenuItemViewSet, basename='menu')
router.register(r'slots', BreakTimeSlotViewSet, basename='slot')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'demand', DemandTrackerViewSet, basename='demand')

# API URLs
api_urlpatterns = router.urls

# Web interface URLs
web_urlpatterns = [
    path('menu/', menu_view, name='menu'),
    path('place-order/', place_order, name='place-order'),
    path('order/<uuid:order_id>/', order_detail, name='order-detail'),
    path('my-orders/', order_history, name='order-history'),
    path('demand-analytics/', demand_analytics, name='demand-analytics'),
]

urlpatterns = api_urlpatterns + web_urlpatterns
