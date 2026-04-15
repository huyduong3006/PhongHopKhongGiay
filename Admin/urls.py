from django.urls import path

from CuocHop import views
from LichHop import views
from . import views
from Admin.Views import views_nguoi_dung, views_nhan_su, views_phong_ban, views_phong_hop

app_name = 'admin'

urlpatterns = [ 
    
    # Core
    path('', views.index, name='index'),
    path('doi-mat-khau/', views.doi_mat_khau, name='doi-mat-khau'),
    path('dang-xuat/', views.dang_xuat, name='dang-xuat'),
    path('reset-mat-khau/', views.reset_mat_khau, name='reset-mat-khau'),
    path('khong-co-quyen/', views.khong_co_quyen, name='khong-co-quyen'),

    # Người dùng
    path('danh-sach-nguoi-dung/', views_nguoi_dung.danh_sach_nguoi_dung, name='danh-sach-nguoi-dung'),
    path('them-nguoi-dung/', views_nguoi_dung.them_nguoi_dung, name='them-nguoi-dung'),
    path('xoa-nguoi-dung/<int:id>/', views_nguoi_dung.xoa_nguoi_dung,name='xoa-nguoi-dung'),
    path('cap-nhat-nguoi-dung/', views_nguoi_dung.cap_nhat_nguoi_dung, name='cap-nhat-nguoi-dung'),
    path('thong-tin-nguoi-dung/<int:id>/', views_nguoi_dung.thong_tin_nguoi_dung, name='thong-tin-nguoi-dung'),
    path('dang-nhap/', views_nguoi_dung.dang_nhap, name='dang-nhap'),
    path("khoa-nguoi-dung/<int:id>/", views_nguoi_dung.khoa_nguoi_dung, name="khoa-nguoi-dung"),
    path("mo-khoa-nguoi-dung/<int:id>/", views_nguoi_dung.mo_khoa_nguoi_dung, name="mo-khoa-nguoi-dung"),
    path('phan-quyen/', views_nguoi_dung.phan_quyen, name='phan-quyen'),
    path('danh-sach-phan-quyen/', views_nguoi_dung.danh_sach_phan_quyen, name='danh-sach-phan-quyen'),
    path('them-phan-quyen/', views_nguoi_dung.them_phan_quyen, name='them-phan-quyen'),
    path('xoa-phan-quyen/<int:id>/', views_nguoi_dung.xoa_phan_quyen, name='xoa-phan-quyen'),
    path('cap-nhat-phan-quyen/', views_nguoi_dung.cap_nhat_phan_quyen, name='cap-nhat-phan-quyen'),
    path('thong-tin-phan-quyen/<int:id>/', views_nguoi_dung.thong_tin_phan_quyen, name='thong-tin-phan-quyen'),

    # Nhân sự
    path('danh-sach-nhan-su/', views_nhan_su.danh_sach_nhan_su, name='danh-sach-nhan-su'),
    path('them-nhan-su/', views_nhan_su.them_nhan_su, name='them-nhan-su'),
    path('xoa-nhan-su/<int:id>/', views_nhan_su.xoa_nhan_su, name='xoa-nhan-su'),
    path('thong-tin-nhan-su/<int:id>/', views_nhan_su.thong_tin_nhan_su, name='thong-tin-nhan-su'),
    path('cap-nhat-nhan-su/', views_nhan_su.cap_nhat_nhan_su, name='cap-nhat-nhan-su'),
    path("profile/", views_nhan_su.profile_nhan_su, name="profile"),

    # Phòng ban
    path("danh-sach-phong-ban/", views_phong_ban.danh_sach_phong_ban, name="danh-sach-phong-ban"),
    path("them-phong-ban/", views_phong_ban.them_phong_ban, name="them-phong-ban"),
    path("xoa-phong-ban/<int:id>/", views_phong_ban.xoa_phong_ban, name="xoa-phong-ban"),
    path("cap-nhat-phong-ban/", views_phong_ban.cap_nhat_phong_ban, name="cap-nhat-phong-ban"),

    # Phòng họp
    path("danh-sach-phong-hop/", views_phong_hop.danh_sach_phong_hop, name="danh-sach-phong-hop"),
    path("them-phong-hop/", views_phong_hop.them_phong_hop, name="them-phong-hop"),
    path("xoa-phong-hop/<int:id>/", views_phong_hop.xoa_phong_hop,name="xoa-phong-hop"),
    path("cap-nhat-phong-hop/", views_phong_hop.cap_nhat_phong_hop, name="cap-nhat-phong-hop"),
    path("thong-tin-phong-hop/<int:id>/", views_phong_hop.thong_tin_phong_hop, name="thong-tin-phong-hop"),

]
