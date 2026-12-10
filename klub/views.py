from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Dogodek, Miza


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
