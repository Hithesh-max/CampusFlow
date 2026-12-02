from django.urls import path
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from core import views as v
urlpatterns=[path('',v.index),path('api/public',v.public),path('api/auth',v.auth),path('api/register',v.register),path('api/state',v.state),path('api/settings',v.settings_update),path('api/files/<str:kind>/<int:pk>',v.file),path('api/<str:key>/<int:pk>/<str:command>',v.action),path('api/<str:key>/<int:pk>',v.resource),path('api/<str:key>',v.resource)]+staticfiles_urlpatterns()
