from django.urls import path
from . import views

app_name = 'speech-to-text'

urlpatterns = [
    path('file-sang-van-ban/', views.file_to_text, name='file-sang-van-ban'),
    path("ghi-am/", views.ghi_am, name="ghi_am"),
    path("luu-file/", views.luu_file_ghi_am, name="luu_file"),
    path("danh-sach-file-ghi-am/", views.danh_sach_file_ghi_am, name="danh_sach_file_ghi_am"),
    path("xoa-file-ghi-am/<int:id>/", views.xoa_file_ghi_am, name="xoa_file_ghi_am"),
    path("thong-tin-file-ghi-am/<int:id>/", views.thong_tin_file_ghi_am, name="thong_tin_file_ghi_am"),
    path("cap-nhat-file-ghi-am/", views.cap_nhat_file_ghi_am, name="cap_nhat_file_ghi_am"),
    path("ai-tom-tat-noi-dung/", views.ai_tom_tat_noi_dung, name="ai_tom_tat_noi_dung"),
    path('transcribe-audio/', views.transcribe_audio, name='transcribe_audio'),
]
