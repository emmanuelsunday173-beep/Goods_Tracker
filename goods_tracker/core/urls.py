from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('orders/<str:tracking_number>/', views.order_detail, name='order_detail'),
    path('complaints/', views.complaint_list, name='complaint_list'),
    path('complaints/new/', views.complaint_new, name='complaint_new'),
]
