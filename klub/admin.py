from django.contrib import admin
from django.db.models import Count, Q

from .models import Dogodek, Izvajalec, Miza, Rezervacija

admin.site.site_header = 'Administracija kluba Polnoč'
admin.site.site_title = 'Polnoč'
admin.site.index_title = 'Upravljanje kluba'


class RezervacijaInline(admin.TabularInline):
    model = Rezervacija
    extra = 0
    fields = ['koda', 'uporabnik', 'miza', 'stevilo_gostov', 'status']
    readonly_fields = ['koda']
    autocomplete_fields = ['uporabnik', 'miza']


@admin.register(Izvajalec)
class IzvajalecAdmin(admin.ModelAdmin):
    list_display = ['ime', 'zanr']
    search_fields = ['ime', 'zanr']


@admin.register(Miza)
class MizaAdmin(admin.ModelAdmin):
    list_display = ['oznaka', 'cona', 'stevilo_sedezev', 'minimalna_poraba']
    list_filter = ['cona']
    search_fields = ['oznaka']


@admin.register(Dogodek)
class DogodekAdmin(admin.ModelAdmin):
    list_display = ['naslov', 'zacetek', 'cena_vstopnice', 'objavljen', 'aktivne_rezervacije']
    list_filter = ['objavljen']
    search_fields = ['naslov', 'izvajalci__ime']
    date_hierarchy = 'zacetek'
    filter_horizontal = ['izvajalci']
    inlines = [RezervacijaInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            st_aktivnih=Count(
                'rezervacije', filter=Q(rezervacije__status__in=Rezervacija.AKTIVNI_STATUSI)
            )
        )

    @admin.display(description='aktivne rezervacije', ordering='st_aktivnih')
    def aktivne_rezervacije(self, obj):
        return obj.st_aktivnih


@admin.register(Rezervacija)
class RezervacijaAdmin(admin.ModelAdmin):
    list_display = [
        'koda', 'dogodek', 'miza', 'uporabnik', 'stevilo_gostov', 'status', 'ustvarjena', 'prihod'
    ]
    list_filter = ['status', 'dogodek']
    search_fields = ['koda', 'uporabnik__username']
    readonly_fields = ['koda', 'ustvarjena']
    autocomplete_fields = ['uporabnik', 'miza']
    list_select_related = ['dogodek', 'miza', 'uporabnik']
    actions = ['potrdi', 'zavrni']

    @admin.action(description='Potrdi izbrane rezervacije')
    def potrdi(self, request, queryset):
        posodobljenih = queryset.update(status=Rezervacija.Status.POTRJENA)
        self.message_user(request, f'Potrjenih rezervacij: {posodobljenih}.')

    @admin.action(description='Zavrni izbrane rezervacije')
    def zavrni(self, request, queryset):
        posodobljenih = queryset.update(status=Rezervacija.Status.ZAVRNJENA)
        self.message_user(request, f'Zavrnjenih rezervacij: {posodobljenih}.')
