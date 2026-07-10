"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from myapp import views

if settings.DEBUG:
    urlpatterns = [
        path('admin/', admin.site.urls),
        path('', views.index, name='index'),
        path('about', views.about, name='about'),
        path('contact', views.contact, name='contact'),
        path('register', views.register, name='register'),
        path('login', views.login, name='login'),
        path('logout', views.logout, name='logout'),
        path('adduser', views.adduser, name='adduser'),
        path('showuser', views.showuser, name='showuser'),
        path('editprofile', views.editprofile, name='editprofile'),
        path('update', views.update, name='update'),
        path('showpackage', views.showpackage, name='showpackage'),
        path('package_booking/<int:booking_id>', views.package_booking, name='package_booking'),
        path('room_booking/<int:room_id>', views.room_booking, name='room_booking'),
        path('pay_success', views.pay_success, name='pay_success'),
        path('showfeedback', views.showfeedback, name='showfeedback'),
        path('find_package', views.find_package, name='find_package'),
        path('pay_status', views.pay_status, name='pay_status'),
        path('user_bookings', views.user_bookings, name='user_bookings'),
        path('cancel_bookings/<int:remove_id>', views.cancel_bookings, name='cancel_bookings'),
        path("cancel_room_bookings/<int:remove_id>", views.cancel_room_bookings, name="cancel_room_bookings"),
        path("rooms", views.showrooms, name="showrooms"),
        path("forgotpwd", views.forgotpwd, name="forgotpwd"),
        path("forgotpassword", views.forgotpassword, name="forgotpassword"),

    ]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
