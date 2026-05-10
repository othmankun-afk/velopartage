from manager.models import Station, Velo

# Stations
s1 = Station.objects.create(nom_station="Gare Centrale", quartier="Centre-Ville", adresse="1 Place de la Gare", capacite_bornes=20, latitude=48.8765, longitude=2.3582)
s2 = Station.objects.create(nom_station="Parc Municipal", quartier="Nord", adresse="10 Avenue du Parc", capacite_bornes=15, latitude=48.8833, longitude=2.3383)
s3 = Station.objects.create(nom_station="Université", quartier="Sud", adresse="Rue de la Science", capacite_bornes=30, latitude=48.8250, longitude=2.3450)
s4 = Station.objects.create(nom_station="Jardin des Plantes", quartier="Est", adresse="57 Rue Cuvier", capacite_bornes=25, latitude=48.8433, longitude=2.3611)

# Velos — values must match model CHOICES exactly (no accents)
Velo.objects.create(identifiant="V-1001", type_velo="Mecanique", batterie_pourcent=100, station=s1, statut="En station")
Velo.objects.create(identifiant="V-1002", type_velo="Electrique", batterie_pourcent=85, station=s1, statut="En station")
Velo.objects.create(identifiant="V-1003", type_velo="Electrique", batterie_pourcent=15, station=s1, statut="Batterie faible")

Velo.objects.create(identifiant="V-2001", type_velo="Mecanique", batterie_pourcent=100, station=s2, statut="En cours de trajet")
Velo.objects.create(identifiant="V-2002", type_velo="Electrique", batterie_pourcent=90, station=s2, statut="En station")

Velo.objects.create(identifiant="V-3001", type_velo="Mecanique", batterie_pourcent=100, station=s3, statut="En reparation")
Velo.objects.create(identifiant="V-3002", type_velo="Electrique", batterie_pourcent=45, station=s3, statut="En station")

print("Data initialized!")
