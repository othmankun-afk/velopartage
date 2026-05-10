from django.contrib import admin
from .models import Station, Velo, Intervention

@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ('nom_station', 'quartier', 'adresse', 'capacite_bornes', 'latitude', 'longitude')
    search_fields = ('nom_station', 'quartier', 'adresse')

@admin.register(Velo)
class VeloAdmin(admin.ModelAdmin):
    list_display = ('identifiant', 'type_velo', 'batterie_pourcent', 'station', 'statut')
    list_filter = ('type_velo', 'statut', 'station')
    search_fields = ('identifiant',)
    list_editable = ('batterie_pourcent', 'station', 'statut')

@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ('velo', 'technicien', 'date_reparation')
    list_filter = ('technicien', 'date_reparation')
    search_fields = ('velo__identifiant', 'technicien__username')
