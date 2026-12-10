from django.urls import path

from . import views

app_name = 'klub'

urlpatterns = [
    path('', views.seznam_dogodkov, name='program'),
    path('dogodki/<int:pk>/', views.podrobnosti_dogodka, name='dogodek'),
    path('racun/registracija/', views.registracija, name='registracija'),
]
