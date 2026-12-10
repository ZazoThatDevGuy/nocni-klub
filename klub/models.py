import secrets

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Izvajalec(models.Model):
    """DJ, bend ali drug izvajalec, ki nastopa na dogodkih."""

    ime = models.CharField('ime', max_length=100)
    zanr = models.CharField('žanr', max_length=60, blank=True)
    opis = models.TextField('opis', blank=True)

    class Meta:
        verbose_name = 'izvajalec'
        verbose_name_plural = 'izvajalci'
        ordering = ['ime']

    def __str__(self):
        return self.ime


class Miza(models.Model):
    """Miza v klubu, ki jo lahko gost rezervira za posamezen dogodek."""

    class Cona(models.TextChoices):
        VIP = 'vip', 'VIP'
        SANK = 'sank', 'Ob šanku'
        TERASA = 'terasa', 'Terasa'

    oznaka = models.CharField('oznaka', max_length=20, unique=True)
    cona = models.CharField('cona', max_length=10, choices=Cona.choices, default=Cona.SANK)
    stevilo_sedezev = models.PositiveSmallIntegerField(
        'število sedežev', validators=[MinValueValidator(1)]
    )
    minimalna_poraba = models.DecimalField(
        'minimalna poraba (€)', max_digits=7, decimal_places=2, default=0
    )

    class Meta:
        verbose_name = 'miza'
        verbose_name_plural = 'mize'
        ordering = ['cona', 'oznaka']

    def __str__(self):
        return f'{self.oznaka} ({self.get_cona_display()}, sedeži: {self.stevilo_sedezev})'


class Dogodek(models.Model):
    """Večer v klubu z enim ali več izvajalci."""

    naslov = models.CharField('naslov', max_length=120)
    opis = models.TextField('opis', blank=True)
    zacetek = models.DateTimeField('začetek')
    cena_vstopnice = models.DecimalField(
        'cena vstopnice (€)', max_digits=6, decimal_places=2, default=0
    )
    kapaciteta = models.PositiveIntegerField('kapaciteta', default=300)
    objavljen = models.BooleanField(
        'objavljen', default=True, help_text='Neobjavljenih dogodkov obiskovalci ne vidijo.'
    )
    izvajalci = models.ManyToManyField(
        Izvajalec, related_name='dogodki', blank=True, verbose_name='izvajalci'
    )

    class Meta:
        verbose_name = 'dogodek'
        verbose_name_plural = 'dogodki'
        ordering = ['zacetek']

    def __str__(self):
        return f'{self.naslov} ({timezone.localtime(self.zacetek):%d. %m. %Y})'

    def get_absolute_url(self):
        return reverse('klub:dogodek', args=[self.pk])

    @property
    def je_mimo(self):
        """Ali se je dogodek že začel."""
        return self.zacetek <= timezone.now()

    def proste_mize(self):
        """Mize, ki za ta dogodek nimajo aktivne rezervacije."""
        zasedene = self.rezervacije.filter(
            status__in=Rezervacija.AKTIVNI_STATUSI
        ).values('miza')
        return Miza.objects.exclude(pk__in=zasedene)


def nova_koda():
    """Kratka koda za vhod brez znakov, ki jih je lahko zamenjati (0/O, 1/I)."""
    abeceda = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    return ''.join(secrets.choice(abeceda) for _ in range(6))


class Rezervacija(models.Model):
    """Rezervacija mize za določen dogodek."""

    class Status(models.TextChoices):
        CAKA = 'caka', 'Čaka na potrditev'
        POTRJENA = 'potrjena', 'Potrjena'
        ZAVRNJENA = 'zavrnjena', 'Zavrnjena'
        PREKLICANA = 'preklicana', 'Preklicana'

    # Statusi, pri katerih je miza za dogodek zasedena.
    AKTIVNI_STATUSI = [Status.CAKA, Status.POTRJENA]

    uporabnik = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rezervacije',
        verbose_name='gost',
    )
    dogodek = models.ForeignKey(
        Dogodek, on_delete=models.CASCADE, related_name='rezervacije', verbose_name='dogodek'
    )
    miza = models.ForeignKey(
        Miza, on_delete=models.PROTECT, related_name='rezervacije', verbose_name='miza'
    )
    stevilo_gostov = models.PositiveSmallIntegerField(
        'število gostov', default=2, validators=[MinValueValidator(1)]
    )
    opomba = models.CharField('opomba', max_length=200, blank=True)
    status = models.CharField(
        'status', max_length=12, choices=Status.choices, default=Status.CAKA
    )
    koda = models.CharField(
        'koda za vhod', max_length=6, unique=True, default=nova_koda, editable=False
    )
    ustvarjena = models.DateTimeField('ustvarjena', auto_now_add=True)
    prihod = models.DateTimeField(
        'prihod', null=True, blank=True, help_text='Kdaj je gost prišel. Označi varnostnik na vhodu.'
    )

    class Meta:
        verbose_name = 'rezervacija'
        verbose_name_plural = 'rezervacije'
        ordering = ['-ustvarjena']

    def __str__(self):
        return f'{self.koda} ({self.miza.oznaka}, {self.dogodek.naslov})'

    @property
    def je_aktivna(self):
        return self.status in self.AKTIVNI_STATUSI

    def clean(self):
        """Pravila, ki veljajo povsod: v obrazcu za goste in v administraciji (#16)."""
        napake = {}
        if self.miza_id and self.stevilo_gostov and self.stevilo_gostov > self.miza.stevilo_sedezev:
            napake['stevilo_gostov'] = (
                f'Za mizo {self.miza.oznaka} je največ {self.miza.stevilo_sedezev} gostov.'
            )
        if self.miza_id and self.dogodek_id and self.je_aktivna:
            zasedena = Rezervacija.objects.filter(
                dogodek_id=self.dogodek_id, miza_id=self.miza_id, status__in=self.AKTIVNI_STATUSI
            ).exclude(pk=self.pk)
            if zasedena.exists():
                napake['miza'] = 'Ta miza za ta večer ni več prosta. Izberi drugo.'
        if napake:
            raise ValidationError(napake)
