from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import RezervacijaForm
from .models import Dogodek, Miza, Rezervacija


def seznam_dogodkov(request):
    """Z1: objavljeni dogodki, ki se še niso začeli, urejeni po datumu."""
    dogodki = (
        Dogodek.objects.filter(objavljen=True, zacetek__gt=timezone.now())
        .prefetch_related('izvajalci')
        .order_by('zacetek')
    )
    return render(request, 'klub/seznam_dogodkov.html', {'dogodki': dogodki})


def podrobnosti_dogodka(request, pk):
    """Z1: opis dogodka in mize, ki so zanj še proste, razvrščene po conah."""
    dogodek = get_object_or_404(
        Dogodek.objects.prefetch_related('izvajalci'), pk=pk, objavljen=True
    )

    cone = []
    if not dogodek.je_mimo:
        proste = list(dogodek.proste_mize())
        for miza in proste:
            # Seznam za izris sedežev okoli mize v predlogi.
            miza.sedezi = range(miza.stevilo_sedezev)
        for vrednost, ime_cone in Miza.Cona.choices:
            mize_v_coni = [miza for miza in proste if miza.cona == vrednost]
            if mize_v_coni:
                cone.append((ime_cone, mize_v_coni))

    return render(
        request, 'klub/podrobnosti_dogodka.html', {'dogodek': dogodek, 'cone': cone}
    )


def izbrana_miza(request, dogodek):
    """Miza, na katero je gost kliknil na tlorisu (?miza=<id>), če je za ta večer še prosta."""
    try:
        pk = int(request.GET.get('miza', ''))
    except ValueError:
        return {}
    if dogodek.proste_mize().filter(pk=pk).exists():
        return {'miza': pk}
    return {}


@login_required
def nova_rezervacija(request, pk):
    """Z3: prijavljen gost rezervira prosto mizo za dogodek."""
    dogodek = get_object_or_404(Dogodek, pk=pk, objavljen=True)
    if dogodek.je_mimo:
        messages.error(request, 'Ta dogodek se je že začel, zato rezervacija ni več mogoča.')
        return redirect(dogodek)

    form = RezervacijaForm(request.POST or None, dogodek=dogodek, initial=izbrana_miza(request, dogodek))
    if request.method == 'POST' and form.is_valid():
        rezervacija = form.save(commit=False)
        rezervacija.uporabnik = request.user
        rezervacija.dogodek = dogodek
        rezervacija.save()
        messages.success(
            request,
            f'Miza {rezervacija.miza.oznaka} je rezervirana. Koda za vhod: {rezervacija.koda}. '
            'Rezervacija čaka na potrditev osebja.',
        )
        return redirect('klub:moje_rezervacije')

    return render(request, 'klub/nova_rezervacija.html', {'dogodek': dogodek, 'form': form})


@login_required
def moje_rezervacije(request):
    """Z4: gost vidi samo svoje rezervacije, prihajajoče posebej od preteklih."""
    rezervacije = Rezervacija.objects.filter(uporabnik=request.user).select_related(
        'dogodek', 'miza'
    )
    zdaj = timezone.now()
    return render(request, 'klub/moje_rezervacije.html', {
        'prihajajoce': rezervacije.filter(dogodek__zacetek__gt=zdaj).order_by('dogodek__zacetek'),
        'pretekle': rezervacije.filter(dogodek__zacetek__lte=zdaj).order_by('-dogodek__zacetek'),
    })


def lastna_rezervacija(request, pk):
    """Rezervacija prijavljenega uporabnika. Za tujo ali neobstoječo vrne 404."""
    return get_object_or_404(
        Rezervacija.objects.select_related('dogodek', 'miza'), pk=pk, uporabnik=request.user
    )


def se_da_spremeniti(request, rezervacija):
    """Spreminjati se da samo aktivno rezervacijo za dogodek, ki se še ni začel."""
    if not rezervacija.je_aktivna:
        messages.error(request, 'Preklicane ali zavrnjene rezervacije ni mogoče spreminjati.')
        return False
    if rezervacija.dogodek.je_mimo:
        messages.error(request, 'Dogodek se je že začel, zato rezervacije ni mogoče spreminjati.')
        return False
    return True


@login_required
def uredi_rezervacijo(request, pk):
    """Z4: gost spremeni število gostov in opombo. Veljajo ista pravila kot pri novi."""
    rezervacija = lastna_rezervacija(request, pk)
    if not se_da_spremeniti(request, rezervacija):
        return redirect('klub:moje_rezervacije')

    form = RezervacijaForm(request.POST or None, instance=rezervacija)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Rezervacija {rezervacija.koda} je posodobljena.')
        return redirect('klub:moje_rezervacije')

    return render(
        request, 'klub/uredi_rezervacijo.html', {'rezervacija': rezervacija, 'form': form}
    )


@login_required
@require_POST
def preklici_rezervacijo(request, pk):
    """Z4: preklic samo prek POST. Miza je potem za ta dogodek spet prosta."""
    rezervacija = lastna_rezervacija(request, pk)
    if se_da_spremeniti(request, rezervacija):
        rezervacija.status = Rezervacija.Status.PREKLICANA
        rezervacija.save(update_fields=['status'])
        messages.success(
            request, f'Rezervacija {rezervacija.koda} je preklicana. Miza je spet prosta.'
        )
    return redirect('klub:moje_rezervacije')


def registracija(request):
    """Z2: nov uporabnik ustvari račun in je takoj prijavljen."""
    if request.user.is_authenticated:
        return redirect('klub:program')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            uporabnik = form.save()
            login(request, uporabnik)
            messages.success(request, 'Račun je ustvarjen. Zdaj lahko rezerviraš mizo.')
            return redirect('klub:program')
    else:
        form = UserCreationForm()

    return render(request, 'registration/registracija.html', {'form': form})


# Osebje brez pravic gre na našo prijavo, ki pove, da račun nima dostopa.
samo_osebje = staff_member_required(login_url='login')


@samo_osebje
def vhod(request):
    """Z6: varnostnik vpiše kodo z gostove rezervacije."""
    koda = request.GET.get('koda', '').strip().upper()
    rezervacija = None
    if koda:
        rezervacija = (
            Rezervacija.objects.select_related('dogodek', 'miza', 'uporabnik')
            .filter(koda=koda)
            .first()
        )
    return render(request, 'klub/vhod.html', {'koda': koda, 'rezervacija': rezervacija})


@samo_osebje
@require_POST
def vhod_oznaci(request, pk):
    """Z6: potrditev rezervacije ali prihod gosta. Prihod rezervacijo tudi potrdi."""
    rezervacija = get_object_or_404(Rezervacija, pk=pk)
    akcija = request.POST.get('akcija')

    if not rezervacija.je_aktivna:
        messages.error(
            request, f'Rezervacija je {rezervacija.get_status_display().lower()}, zato je ni mogoče spremeniti.'
        )
    elif akcija == 'potrdi':
        rezervacija.status = Rezervacija.Status.POTRJENA
        rezervacija.save(update_fields=['status'])
        messages.success(request, f'Rezervacija {rezervacija.koda} je potrjena.')
    elif akcija == 'prihod' and rezervacija.prihod is None:
        rezervacija.prihod = timezone.now()
        rezervacija.status = Rezervacija.Status.POTRJENA
        rezervacija.save(update_fields=['prihod', 'status'])
        messages.success(request, f'Prihod za {rezervacija.koda} je označen.')

    return redirect(f"{reverse('klub:vhod')}?koda={rezervacija.koda}")
