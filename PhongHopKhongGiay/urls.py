from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', include('TrangChu.urls')),
    path('lich-hop/', include('LichHop.urls')),
    path('speech-to-text/', include('SpeechToText.urls')),
    path('cuoc-hop/', include('CuocHop.urls')),
    path('admin/', include('Admin.urls')),

    path('django-admin/', admin.site.urls),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
