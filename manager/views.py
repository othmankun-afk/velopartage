from django.shortcuts import render, redirect, get_object_or_404
from .models import Station, Velo, Intervention
from .forms import VeloForm, StationForm, InterventionForm, UserForm, UserEditForm
from django.db.models import Q, Count
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.utils import timezone


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Compte créé pour {username} ! Vous pouvez maintenant vous connecter.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    stations = Station.objects.annotate(
        available_count=Count('velos', filter=Q(velos__statut='En station'))
    )
    velos = Velo.objects.all()
    
    search_query = request.GET.get('search_station', '').strip()
    station_id = request.GET.get('station')
    type_velo = request.GET.get('type_velo')
    statut = request.GET.get('statut')
    charge = request.GET.get('charge')
    maint = request.GET.get('maintenance')

    if search_query:
        # Filter velos by ID, station name, or type
        velos = velos.filter(
            Q(identifiant__icontains=search_query) |
            Q(station__nom_station__icontains=search_query) |
            Q(type_velo__icontains=search_query) |
            Q(station__quartier__icontains=search_query)
        )
        # Filter stations by name or quartier OR if they contain a matching bike
        matching_station_ids = velos.values_list('station_id', flat=True).distinct()
        stations = stations.filter(
            Q(nom_station__icontains=search_query) | 
            Q(quartier__icontains=search_query) |
            Q(id__in=matching_station_ids)
        )
        
    if station_id:
        velos = velos.filter(station_id=station_id)
        stations = stations.filter(id=station_id)
        
    if type_velo:
        velos = velos.filter(type_velo=type_velo)
        
    if statut:
        velos = velos.filter(statut=statut)

    if charge == 'low':
        velos = velos.filter(batterie_pourcent__lt=20)
    elif charge == 'mid':
        velos = velos.filter(batterie_pourcent__gte=20, batterie_pourcent__lte=50)
    elif charge == 'high':
        velos = velos.filter(batterie_pourcent__gt=50)

    if maint == 'yes':
        velos = velos.filter(Q(statut='En reparation') | Q(statut='Batterie faible'))

    # Calculate counts
    total_velos_count = Velo.objects.count()
    en_station_count = Velo.objects.filter(statut='En station').count()
    en_trajet_count = Velo.objects.filter(statut='En cours de trajet').count()
    en_reparation_count = Velo.objects.filter(statut='En reparation').count()
    batterie_faible_count = Velo.objects.filter(batterie_pourcent__lt=20).count()

    stats = {
        'total': total_velos_count,
        'en_station': en_station_count,
        'en_trajet': en_trajet_count,
        'en_reparation': en_reparation_count,
        'batterie_faible': batterie_faible_count,
    }

    context = {
        'stations': stations,
        'velos': velos,
        'types': Velo.TYPE_CHOICES,
        'statuts': Velo.STATUT_CHOICES,
        'stats': stats,
        'active_page': 'dashboard',
        'now': timezone.now(),
    }
    return render(request, 'manager/dashboard.html', context)


# ═══════════════════════════════════════════
#  VELO CRUD
# ═══════════════════════════════════════════

@login_required
def gestion_parc(request):
    velos = Velo.objects.select_related('station').all()
    
    q = request.GET.get('q')
    if q:
        velos = velos.filter(
            Q(identifiant__icontains=q) |
            Q(station__nom_station__icontains=q) |
            Q(type_velo__icontains=q)
        )
    
    form = VeloForm()
    
    context = {
        'velos': velos,
        'total_velos': Velo.objects.count(),
        'en_station': Velo.objects.filter(statut='En station').count(),
        'batterie_faible': Velo.objects.filter(batterie_pourcent__lt=20).count(),
        'en_reparation': Velo.objects.filter(statut='En reparation').count(),
        'active_page': 'gestion_parc',
        'form': form,
        'now': timezone.now(),
    }
    return render(request, 'manager/gestion_parc.html', context)


@login_required
def velo_add(request):
    if request.method == 'POST':
        form = VeloForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vélo ajouté avec succès !')
            return redirect('gestion_parc')
        else:
            messages.error(request, 'Erreur lors de l\'ajout du vélo. Vérifiez les champs.')
    else:
        form = VeloForm()
    return render(request, 'manager/velo_add.html', {'form': form})


@login_required
def velo_edit(request, pk):
    velo = get_object_or_404(Velo, pk=pk)
    if request.method == 'POST':
        form = VeloForm(request.POST, instance=velo)
        if form.is_valid():
            form.save()
            messages.success(request, f'Vélo {velo.identifiant} modifié avec succès !')
            return redirect('gestion_parc')
        else:
            messages.error(request, 'Erreur lors de la modification.')
    else:
        form = VeloForm(instance=velo)
    
    context = {
        'form': form,
        'velo': velo,
        'active_page': 'gestion_parc',
    }
    return render(request, 'manager/velo_edit.html', context)


@login_required
def velo_delete(request, pk):
    velo = get_object_or_404(Velo, pk=pk)
    if request.method == 'POST':
        identifiant = velo.identifiant
        velo.delete()
        messages.success(request, f'Vélo {identifiant} supprimé avec succès.')
    return redirect('gestion_parc')


# ═══════════════════════════════════════════
#  STATION CRUD
# ═══════════════════════════════════════════

@login_required
def inventaire_stations(request):
    stations = Station.objects.annotate(velo_count=Count('velos')).all()
    
    q = request.GET.get('q')
    if q:
        stations = stations.filter(
            Q(nom_station__icontains=q) |
            Q(quartier__icontains=q) |
            Q(adresse__icontains=q)
        )
    
    total_capacite = sum(s.capacite_bornes for s in stations)
    total_velos_en_station = sum(s.velo_count for s in stations)
    bornes_libres = total_capacite - total_velos_en_station
    
    form = StationForm()
    
    context = {
        'stations': stations,
        'total_stations': stations.count(),
        'total_capacite': total_capacite,
        'total_velos_en_station': total_velos_en_station,
        'bornes_libres': bornes_libres,
        'active_page': 'inventaire_stations',
        'form': form,
    }
    return render(request, 'manager/inventaire_stations.html', context)


@login_required
def station_add(request):
    if request.method == 'POST':
        form = StationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Station ajoutée avec succès !')
            return redirect('inventaire_stations')
        else:
            messages.error(request, 'Erreur lors de l\'ajout de la station.')
    else:
        form = StationForm()
    return render(request, 'manager/station_add.html', {'form': form})


@login_required
def station_edit(request, pk):
    station = get_object_or_404(Station, pk=pk)
    if request.method == 'POST':
        form = StationForm(request.POST, instance=station)
        if form.is_valid():
            form.save()
            messages.success(request, f'Station {station.nom_station} modifiée avec succès !')
            return redirect('inventaire_stations')
        else:
            messages.error(request, 'Erreur lors de la modification.')
    else:
        form = StationForm(instance=station)
    
    context = {
        'form': form,
        'station': station,
        'active_page': 'inventaire_stations',
    }
    return render(request, 'manager/station_edit.html', context)


@login_required
def station_delete(request, pk):
    station = get_object_or_404(Station, pk=pk)
    if request.method == 'POST':
        nom = station.nom_station
        station.delete()
        messages.success(request, f'Station {nom} supprimée avec succès.')
    return redirect('inventaire_stations')


# ═══════════════════════════════════════════
#  INTERVENTION CRUD
# ═══════════════════════════════════════════

@login_required
def intervention_add(request):
    if request.method == 'POST':
        form = InterventionForm(request.POST)
        if form.is_valid():
            intervention = form.save(commit=False)
            intervention.technicien = request.user
            
            # Update velo status
            velo = intervention.velo
            velo.statut = 'En reparation'
            velo.save()
            
            intervention.save()
            messages.success(request, f'Intervention enregistrée pour {velo.identifiant} !')
            return redirect(request.META.get('HTTP_REFERER', 'gestion_parc'))
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Erreur ({field}): {error}")
    return redirect(request.META.get('HTTP_REFERER', 'gestion_parc'))



# ═══════════════════════════════════════════
#  ADMIN-ONLY PAGES
# ═══════════════════════════════════════════

@login_required
@user_passes_test(lambda u: u.is_staff)
def utilisateurs(request):
    users = User.objects.all()
    
    q = request.GET.get('q')
    if q:
        users = users.filter(
            Q(username__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(email__icontains=q)
        )
    
    context = {
        'users': users,
        'total_users': User.objects.count(),
        'active_users': User.objects.filter(is_active=True).count(),
        'staff_users': User.objects.filter(is_staff=True).count(),
        'total_interventions': Intervention.objects.count(),
        'active_page': 'utilisateurs',
        'form': UserForm(),
    }
    return render(request, 'manager/utilisateurs.html', context)


@login_required
@user_passes_test(lambda u: u.is_staff)
def user_add(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Utilisateur ajouté avec succès !')
            return redirect('utilisateurs')
        else:
            messages.error(request, 'Erreur lors de l\'ajout de l\'utilisateur.')
    else:
        form = UserForm()
    return render(request, 'manager/user_add.html', {'form': form})


@login_required
@user_passes_test(lambda u: u.is_staff)
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Profil de {user.username} mis à jour.')
            return redirect('utilisateurs')
    else:
        form = UserEditForm(instance=user)
    
    return render(request, 'manager/user_edit.html', {'form': form, 'user_to_edit': user})


@login_required
@user_passes_test(lambda u: u.is_staff)
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'Utilisateur {username} supprimé.')
    return redirect('utilisateurs')


@login_required
def rapports(request):
    total_velos = Velo.objects.count()
    total_stations = Station.objects.count()
    total_interventions = Intervention.objects.count()
    batterie_faible_count = Velo.objects.filter(batterie_pourcent__lt=20).count()
    
    # Percentages
    pct_batterie_faible = round(batterie_faible_count / total_velos * 100) if total_velos else 0
    
    # Fleet composition
    mecaniques = Velo.objects.filter(type_velo='Mecanique').count()
    electriques = Velo.objects.filter(type_velo='Electrique').count()
    pct_mecanique = round(mecaniques / total_velos * 100) if total_velos else 0
    pct_electrique = round(electriques / total_velos * 100) if total_velos else 0
    
    # Status distribution
    statut_distribution = (
        Velo.objects.values('statut')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    
    # Station stats with occupancy rate
    station_stats = []
    for s in Station.objects.annotate(velo_count=Count('velos')).all():
        taux = round(s.velo_count / s.capacite_bornes * 100) if s.capacite_bornes else 0
        station_stats.append({
            'nom_station': s.nom_station,
            'quartier': s.quartier,
            'velo_count': s.velo_count,
            'capacite_bornes': s.capacite_bornes,
            'taux': taux,
        })
    station_stats.sort(key=lambda x: x['taux'], reverse=True)
    
    # Recent interventions
    recent_interventions = Intervention.objects.select_related('velo', 'technicien').order_by('-date_reparation')[:10]
    
    context = {
        'total_velos': total_velos,
        'total_stations': total_stations,
        'total_interventions': total_interventions,
        'pct_batterie_faible': pct_batterie_faible,
        'mecaniques': mecaniques,
        'electriques': electriques,
        'pct_mecanique': pct_mecanique,
        'pct_electrique': pct_electrique,
        'statut_distribution': statut_distribution,
        'station_stats': station_stats,
        'recent_interventions': recent_interventions,
        'active_page': 'rapports',
    }
    return render(request, 'manager/rapports.html', context)