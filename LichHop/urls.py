from django.urls import path
from LichHop import views

app_name = 'lich-hop'

urlpatterns = [
    path('tao-lich-hop/', views.tao_lich_hop, name='tao-lich-hop'),
    path('danh-sach-lich-hop-cho-duyet/', views.lich_hop_cho_duyet, name='danh-sach-lich-hop-cho-duyet'),
    path('cap-nhat-trang-thai-duyet/', views.cap_nhat_trang_thai_lich_hop, name='cap-nhat-trang-thai-duyet'),
    path('danh-sach-lich-hop-da-duyet/', views.lich_hop_da_duyet, name='danh-sach-lich-hop-da-duyet'),
    path('danh-sach-lich-hop-bi-tu-choi/', views.lich_hop_bi_tu_choi, name='danh-sach-lich-hop-bi-tu-choi'),
    path('tu-choi-lich-hop/', views.tu_choi_lich_hop, name='tu-choi-lich-hop'),
    path('xoa-lich-hop/<int:id>/', views.xoa_lich_hop, name='xoa-lich-hop'),
    path('chi-tiet-lich-hop/<int:id>/', views.chi_tiet_lich_hop, name='chi-tiet-lich-hop'),
    path('cap-nhat-lich-hop/', views.cap_nhat_lich_hop, name='cap-nhat-lich-hop'),
    path('lich-su-cap-nhat/<int:id>/', views.lich_su_cap_nhat, name='lich-su-cap-nhat'),
    path('gui-thong-bao-lich-hop/', views.gui_thong_bao_lich_hop, name='gui-thong-bao-lich-hop'),
    path('danh-sach-lich-hop-ca-nhan/', views.ds_file_bao_cao, name='danh-sach-lich-hop-ca-nhan'),
    path("upload-report/", views.upload_report, name="upload_report"),
]

