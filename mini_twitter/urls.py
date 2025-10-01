from django.contrib import admin
from django.urls import path, include        # include permet d’inclure les urls de l’app
from django.conf import settings
from django.conf.urls.static import static  # pour servir les fichiers media (avatars)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),         # toutes les urls de ton app core
]

# Servir les fichiers médias pendant le développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
