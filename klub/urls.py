from django.urls import path

from . import views

app_name = 'klub'

urlpatterns = [
    path('', views.seznam_dogodkov, name='program'),
    path('dogodki/<int:pk>/', views.podrobnosti_dogodka, name='dogodek'),
    path('dogodki/<int:pk>/rezerviraj/', views.nova_rezervacija, name='rezerviraj'),
    path('racun/registracija/', views.registracija, name='registracija'),
]
