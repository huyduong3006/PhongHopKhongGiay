from django.urls import path
from CuocHop import views

app_name = 'cuoc-hop'

urlpatterns = [
    path('tao-bien-ban-tu-dong/', views.tao_bien_ban_tu_dong, name='tao-bien-ban-tu-dong'),
    path('tao-bien-ban-nhap-ai/', views.tao_bien_ban_nhap_ai, name='tao-bien-ban-nhap-ai'),
    path('tao-bien-ban-pdf-ai/', views.xuat_bien_ban_pdf, name='tao-bien-ban-pdf-ai'),
    path('tao-cuoc-hop/', views.tao_cuoc_hop, name='tao-cuoc-hop'),
    path('diem-danh-cuoc-hop/', views.diem_danh_cuoc_hop, name='diem-danh-cuoc-hop'),
    path('luu-diem-danh/', views.luuDiemDanh, name='luu_diem_danh'),
    path('preview-csv/', views.preview_csv, name='preview_csv'),
    path('nhan-su-co-mat/<int:cuoc_hop_id>/', views.nhanSuCoMat, name='nhan-su-co-mat'),
]

