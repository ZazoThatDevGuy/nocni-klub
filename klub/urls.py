from django.urls import path

from . import views

app_name = 'klub'

urlpatterns = [
    path('', views.seznam_dogodkov, name='program'),
    path('dogodki/<int:pk>/', views.podrobnosti_dogodka, name='dogodek'),
    path('dogodki/<int:pk>/rezerviraj/', views.nova_rezervacija, name='rezerviraj'),
    path('rezervacije/', views.moje_rezervacije, name='moje_rezervacije'),
    path('rezervacije/<int:pk>/uredi/', views.uredi_rezervacijo, name='uredi_rezervacijo'),
    path('rezervacije/<int:pk>/preklici/', views.preklici_rezervacijo, name='preklici_rezervacijo'),
    path('vhod/', views.vhod, name='vhod'),
    path('vhod/<int:pk>/', views.vhod_oznaci, name='vhod_oznaci'),
    path('racun/registracija/', views.registracija, name='registracija'),
]
