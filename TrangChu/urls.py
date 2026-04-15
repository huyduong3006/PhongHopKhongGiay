from django.urls import path
from TrangChu import views

app_name = 'trang-chu'

urlpatterns = [
    path('', views.trangchu, name='trang-chu'),
]
