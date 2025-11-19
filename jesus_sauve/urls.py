"""
URL configuration for jesus_sauve project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from app import views

urlpatterns = [
    path('', views.home, name='home'), 
    path('admin/', admin.site.urls),
    # path('api/', include('app.urls')),   # <- point d'entrée API
        # content lists: /api/content/messages/  /api/content/miracles/  /api/content/bonus/
    path('content/<str:type>/', views.ContentListView.as_view(), name='content-list'),
    path('content/detail/<int:pk>/', views.ContentDetailView.as_view(), name='content-detail'),

    # accepter Jésus-Christ
    path('conversion/', views.ConversionCreateView.as_view(), name='conversion-create'),

    # contact
    path('contact/', views.ContactCreateView.as_view(), name='contact-create'),

    # share
    path('share/', views.share_info, name='share-info'),

    # languages
    path('languages/', views.languages_list, name='languages-list'),
    # path('languages/set/', views.set_device_language, name='languages-set'),
    path('device-language/', views.set_device_language, name='device-language'),
    path('api/device-language/', views.get_device_language, name='device-language-get'),
    # path('api/translate-items/', views.translate_items, name='translate_items'),

    path('messages/', views.messages_list, name='messages_list'),
    path('messages/<int:pk>/', views.messages_detail, name='messages_detail'),

    path('miracles/', views.miracles_list, name='miracles_list'),
    path('miracles/<int:pk>/', views.miracles_detail, name='miracles_detail'),

    path('bonus/', views.bonus_list, name='bonus_list'),
    path('bonus/<int:pk>/', views.bonus_detail, name='bonus_detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
