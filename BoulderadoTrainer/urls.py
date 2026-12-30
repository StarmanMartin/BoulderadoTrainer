"""
URL configuration for BoulderadoTrainer project.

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
from django.urls import path, re_path, include
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static
from django.views.i18n import JavaScriptCatalog

urlpatterns = [
    re_path('sdc_view/sdc_tools/', include('sdc_tools.sdc_urls')),
    re_path('sdc_view/sdc_user/', include('sdc_user.sdc_urls')),
    # scd view below
    path('sdc_view/main_app/', include('main_app.sdc_urls')),

    path('admin/', admin.site.urls),
]
def index(request, sdc_path=None):
    return render(request, 'index.html', {'VERSION': settings.VERSION, 'debug': settings.DEBUG, 'server_call_via_web_socket': settings.SERVER_CALL_VIA_WEB_SOCKET})

urlpatterns += [
    re_path(r'^jsi18n/$', JavaScriptCatalog.as_view(), name='javascript-catalog'),
    path('i18n/', include('django.conf.urls.i18n')),
    path('', index, name='sdc_index'),
    # The path is an argument, because set_language builds the address of the page again from it.
    re_path(r'^(?P<sdc_path>.*~.*)$', index, name='sdc_index_2'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)