from django.db import models
from django.contrib.auth.models import User

class Station(models.Model):
    nom_station = models.CharField(max_length=100)
    quartier = models.CharField(max_length=100)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    capacite_bornes = models.IntegerField()
    latitude = models.FloatField(default=48.8566) # Default Paris
    longitude = models.FloatField(default=2.3522)

    def __str__(self):
        return self.nom_station

class Velo(models.Model):
    TYPE_CHOICES = [
        ('Mecanique', 'Mecanique'),
        ('Electrique', 'Electrique'),
    ]
    
    STATUT_CHOICES = [
        ('En station', 'En station'),
        ('En cours de trajet', 'En cours de trajet'),
        ('En reparation', 'En reparation'),
        ('Batterie faible', 'Batterie faible'),
    ]

    identifiant = models.CharField(max_length=50, unique=True)
    type_velo = models.CharField(max_length=20, choices=TYPE_CHOICES)
    batterie_pourcent = models.IntegerField(default=100)
    station = models.ForeignKey(Station, on_delete=models.SET_NULL, null=True, blank=True, related_name='velos')
    statut = models.CharField(max_length=50, choices=STATUT_CHOICES, default='En station')

    def save(self, *args, **kwargs):
        if self.batterie_pourcent < 20 and self.statut == 'En station':
            self.statut = 'Batterie faible'
        elif self.batterie_pourcent >= 20 and self.statut == 'Batterie faible':
            self.statut = 'En station'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.identifiant} ({self.type_velo})"

class Intervention(models.Model):
    velo = models.ForeignKey(Velo, on_delete=models.CASCADE, related_name='interventions')
    technicien = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    description_panne = models.TextField()
    date_reparation = models.DateTimeField()

    def __str__(self):
        return f"Intervention sur {self.velo.identifiant} par {self.technicien}"
