from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('buy/', views.buy_lotto, name='buy_lotto'),
    path('tickets/<int:ticket_id>/check/', views.check_ticket, name='check_ticket'),
    path('manage/draw/', views.draw_lotto, name='draw_lotto'),
    path('manage/results/', views.admin_results, name='admin_results'),
]
