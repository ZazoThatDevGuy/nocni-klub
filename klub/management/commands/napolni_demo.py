from datetime import datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from klub.models import Dogodek, Izvajalec, Miza

IZVAJALCI = [
    ('Vrtinec', 'techno', 'Dolgi seti in temni basi.'),
    ('Nika Lunar', 'melodični house', 'Rezidentka kluba, znana po sončnih vzhodih na terasi.'),
    ('Bas Brigada', 'drum and bass', 'Trio, ki vrti hitro in glasno.'),
    ('Sintetika', 'elektro', 'Živi nastop z analognimi sintetizatorji.'),
    ('Mirko Megaherc', 'disko in funk', 'Plošče iz osemdesetih in nekaj presenečenj.'),
]

MIZE = [
    ('VIP 1', Miza.Cona.VIP, 8, Decimal('300')),
    ('VIP 2', Miza.Cona.VIP, 8, Decimal('300')),
    ('VIP 3', Miza.Cona.VIP, 6, Decimal('250')),
    ('Šank 1', Miza.Cona.SANK, 4, Decimal('60')),
    ('Šank 2', Miza.Cona.SANK, 4, Decimal('60')),
    ('Šank 3', Miza.Cona.SANK, 2, Decimal('40')),
    ('Terasa 1', Miza.Cona.TERASA, 6, Decimal('0')),
    ('Terasa 2', Miza.Cona.TERASA, 6, Decimal('0')),
]

# (naslov, dni od naslednjega petka, cena, objavljen, izvajalci, opis)
DOGODKI = [
    ('Polnočni petek', 0, Decimal('12'), True, ['Nika Lunar', 'Vrtinec'],
     'Odpiramo ob 23.00. Do polnoči je vstop za imetnike študentske izkaznice brezplačen.'),
    ('Techno klet', 1, Decimal('15'), True, ['Vrtinec', 'Sintetika'],
     'Spodnji oder in zvočni sistem na polno.'),
    ('Disko osemdesetih', 7, Decimal('10'), True, ['Mirko Megaherc'],
     'Bleščice so zaželene, ne pa obvezne.'),
    ('Hitri ritmi', 8, Decimal('14'), True, ['Bas Brigada', 'Sintetika'],
     'Drum and bass do jutra.'),
    ('Skrivni gost', 21, Decimal('20'), False, [],
     'Osnutek. Ime gosta objavimo, ko podpišemo pogodbo.'),
    ('Otvoritev sezone', -7, Decimal('0'), True, ['Nika Lunar', 'Mirko Megaherc'],
     'Večer, s katerim smo odprli sezono.'),
]


def naslednji_petek(danes):
    dni = (4 - danes.weekday()) % 7 or 7
    return danes + timedelta(days=dni)


class Command(BaseCommand):
    help = 'Napolni bazo s testnimi podatki. Datumi dogodkov so od naslednjega petka naprej.'

    def handle(self, *args, **options):
        izvajalci = {}
        for ime, zanr, opis in IZVAJALCI:
            izvajalci[ime], _ = Izvajalec.objects.update_or_create(
                ime=ime, defaults={'zanr': zanr, 'opis': opis}
            )

        for oznaka, cona, sedezi, poraba in MIZE:
            Miza.objects.update_or_create(
                oznaka=oznaka,
                defaults={'cona': cona, 'stevilo_sedezev': sedezi, 'minimalna_poraba': poraba},
            )

        petek = naslednji_petek(timezone.localdate())
        for naslov, zamik, cena, objavljen, imena, opis in DOGODKI:
            zacetek = timezone.make_aware(
                datetime.combine(petek + timedelta(days=zamik), time(23, 0))
            )
            dogodek, _ = Dogodek.objects.update_or_create(
                naslov=naslov,
                defaults={
                    'zacetek': zacetek,
                    'cena_vstopnice': cena,
                    'objavljen': objavljen,
                    'opis': opis,
                },
            )
            dogodek.izvajalci.set([izvajalci[ime] for ime in imena])

        self.stdout.write(self.style.SUCCESS(
            f'Pripravljeno: {len(IZVAJALCI)} izvajalcev, {len(MIZE)} miz, {len(DOGODKI)} dogodkov.'
        ))
