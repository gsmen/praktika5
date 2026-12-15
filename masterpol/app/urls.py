from django.urls import path
from .views import (
    HomeView,
    PartnerListView, PartnerDetailView, PartnerCreateView,
    OrderListView, OrderDetailView, OrderCreateView,
    calculate_material, export_partners_csv, login_logs,
)

urlpatterns = [
    # Главная страница (CBV)
    path('', HomeView.as_view(), name='home'),

    # Партнёры
    path('partners/', PartnerListView.as_view(), name='partners_list'),
    path('partners/<int:pk>/', PartnerDetailView.as_view(), name='partner_detail'),
    path('partners/add/', PartnerCreateView.as_view(), name='add_partner'),
    path('partners/export/', export_partners_csv, name='export_partners_csv'),
    path('partners/calculate-material/', calculate_material, name='calculate_material'),

    # Заявки
    path('orders/', OrderListView.as_view(), name='orders_list'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('orders/add/', OrderCreateView.as_view(), name='add_order'),

    # Журнал входов
    path('login-logs/', login_logs, name='login_logs'),
]