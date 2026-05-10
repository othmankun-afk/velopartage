from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('', views.dashboard, name='dashboard'),

    # Vélos
    path('gestion-parc/', views.gestion_parc, name='gestion_parc'),
    path('velo/ajouter/', views.velo_add, name='velo_add'),
    path('velo/<int:pk>/modifier/', views.velo_edit, name='velo_edit'),
    path('velo/<int:pk>/supprimer/', views.velo_delete, name='velo_delete'),

    # Stations
    path('stations/', views.inventaire_stations, name='inventaire_stations'),
    path('station/ajouter/', views.station_add, name='station_add'),
    path('station/<int:pk>/modifier/', views.station_edit, name='station_edit'),
    path('station/<int:pk>/supprimer/', views.station_delete, name='station_delete'),

    # Interventions
    path('intervention/ajouter/', views.intervention_add, name='intervention_add'),

    # Admin pages
    path('utilisateurs/', views.utilisateurs, name='utilisateurs'),
    path('utilisateurs/ajouter/', views.user_add, name='user_add'),
    path('utilisateurs/<int:pk>/modifier/', views.user_edit, name='user_edit'),
    path('utilisateurs/<int:pk>/supprimer/', views.user_delete, name='user_delete'),
    path('rapports/', views.rapports, name='rapports'),
]
