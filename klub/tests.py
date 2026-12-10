from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Dogodek, Miza, Rezervacija


class PodatkiZaTeste(TestCase):
    """Skupni podatki: gost, dve mizi in dogodek čez tri dni."""

    @classmethod
    def setUpTestData(cls):
        cls.gost = User.objects.create_user('gost', password='geslo-za-teste-123')
        cls.miza = Miza.objects.create(oznaka='Šank 1', stevilo_sedezev=4)
        cls.vip = Miza.objects.create(oznaka='VIP 1', cona=Miza.Cona.VIP, stevilo_sedezev=8)
        cls.dogodek = Dogodek.objects.create(
            naslov='Polnočni petek', zacetek=timezone.now() + timedelta(days=3)
        )

    def rezerviraj(self, dogodek=None, **podatki):
        """Pošlje obrazec za novo rezervacijo in vrne odgovor."""
        dogodek = dogodek or self.dogodek
        podatki = {'miza': self.miza.pk, 'stevilo_gostov': 2, 'opomba': '', **podatki}
        return self.client.post(reverse('klub:rezerviraj', args=[dogodek.pk]), podatki)


class ProgramTest(PodatkiZaTeste):
    """Z1 (#3): program dogodkov in stran dogodka."""

    def test_program_kaze_samo_objavljene_prihodnje_dogodke_po_datumu(self):
        zdaj = timezone.now()
        Dogodek.objects.create(naslov='Kasneje', zacetek=zdaj + timedelta(days=10))
        Dogodek.objects.create(naslov='Jutri', zacetek=zdaj + timedelta(days=1))
        Dogodek.objects.create(naslov='Osnutek', zacetek=zdaj + timedelta(days=2), objavljen=False)
        Dogodek.objects.create(naslov='Včeraj', zacetek=zdaj - timedelta(days=1))

        odgovor = self.client.get(reverse('klub:program'))

        naslovi = [dogodek.naslov for dogodek in odgovor.context['dogodki']]
        self.assertEqual(naslovi, ['Jutri', 'Polnočni petek', 'Kasneje'])

    def test_prazen_program_to_jasno_napise(self):
        Dogodek.objects.all().delete()
        odgovor = self.client.get(reverse('klub:program'))
        self.assertContains(odgovor, 'Ni prihajajočih dogodkov')

    def test_neobjavljen_ali_neobstojec_dogodek_vrne_404(self):
        osnutek = Dogodek.objects.create(
            naslov='Osnutek', zacetek=timezone.now() + timedelta(days=2), objavljen=False
        )
        self.assertEqual(self.client.get(osnutek.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.get(reverse('klub:dogodek', args=[9999])).status_code, 404)

    def test_stran_dogodka_kaze_samo_proste_mize(self):
        Rezervacija.objects.create(uporabnik=self.gost, dogodek=self.dogodek, miza=self.vip)

        odgovor = self.client.get(self.dogodek.get_absolute_url())

        prikazane = [miza for _, mize in odgovor.context['cone'] for miza in mize]
        self.assertEqual(prikazane, [self.miza])


class UporabniskiRacunTest(TestCase):
    """Z2 (#4): registracija, prijava in odjava."""

    def test_po_registraciji_je_uporabnik_prijavljen(self):
        odgovor = self.client.post(reverse('klub:registracija'), {
            'username': 'novi', 'password1': 'Dolgo-geslo-2026', 'password2': 'Dolgo-geslo-2026',
        }, follow=True)
        self.assertTrue(odgovor.context['user'].is_authenticated)
        self.assertContains(odgovor, 'novi')

    def test_gesli_ki_se_ne_ujemata_registracija_zavrne(self):
        self.client.post(reverse('klub:registracija'), {
            'username': 'novi', 'password1': 'Dolgo-geslo-2026', 'password2': 'Drugo-geslo-2026',
        })
        self.assertFalse(User.objects.filter(username='novi').exists())

    def test_napacno_geslo_uporabnika_ne_prijavi(self):
        User.objects.create_user('gost', password='Pravo-geslo-2026')
        odgovor = self.client.post(reverse('login'), {'username': 'gost', 'password': 'napacno'})
        self.assertEqual(odgovor.status_code, 200)
        self.assertTrue(odgovor.context['form'].errors)
        self.assertFalse(odgovor.context['user'].is_authenticated)

    def test_odjava_dela_samo_prek_post(self):
        self.client.force_login(User.objects.create_user('gost', password='Pravo-geslo-2026'))
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.client.post(reverse('logout'))
        self.assertFalse(self.client.get(reverse('klub:program')).context['user'].is_authenticated)


class ModeliTest(PodatkiZaTeste):
    """Z5 (#2): koda za vhod in proste mize."""

    def test_koda_za_vhod_se_ustvari_sama_brez_zamenljivih_znakov(self):
        kode = {
            Rezervacija.objects.create(
                uporabnik=self.gost, dogodek=self.dogodek, miza=self.miza,
                status=Rezervacija.Status.PREKLICANA,
            ).koda
            for _ in range(20)
        }
        self.assertEqual(len(kode), 20)
        for koda in kode:
            self.assertEqual(len(koda), 6)
            self.assertFalse(set(koda) & set('0O1I'), koda)

    def test_proste_mize_upostevajo_samo_aktivne_rezervacije(self):
        rezervacija = Rezervacija.objects.create(
            uporabnik=self.gost, dogodek=self.dogodek, miza=self.vip
        )
        self.assertNotIn(self.vip, self.dogodek.proste_mize())

        rezervacija.status = Rezervacija.Status.ZAVRNJENA
        rezervacija.save()
        self.assertIn(self.vip, self.dogodek.proste_mize())


class RezervacijaMizeTest(PodatkiZaTeste):
    """Z3 (#5): rezervacija mize."""

    def test_neprijavljen_uporabnik_gre_na_prijavo(self):
        url = reverse('klub:rezerviraj', args=[self.dogodek.pk])
        odgovor = self.client.get(url)
        self.assertRedirects(odgovor, f"{reverse('login')}?next={url}")

    def test_prijavljen_gost_vidi_obrazec_s_prostimi_mizami(self):
        self.client.force_login(self.gost)
        odgovor = self.client.get(reverse('klub:rezerviraj', args=[self.dogodek.pk]))
        self.assertEqual(odgovor.status_code, 200)
        self.assertContains(odgovor, 'Polnočni petek')
        self.assertContains(odgovor, 'VIP 1')

    def test_uspesna_rezervacija_caka_in_gost_vidi_kodo(self):
        self.client.force_login(self.gost)
        odgovor = self.rezerviraj(stevilo_gostov=3, opomba='Rojstni dan')

        rezervacija = Rezervacija.objects.get()
        self.assertEqual(rezervacija.uporabnik, self.gost)
        self.assertEqual(rezervacija.dogodek, self.dogodek)
        self.assertEqual(rezervacija.miza, self.miza)
        self.assertEqual(rezervacija.stevilo_gostov, 3)
        self.assertEqual(rezervacija.status, Rezervacija.Status.CAKA)
        sporocila = [str(s) for s in odgovor.wsgi_request._messages]
        self.assertTrue(any(rezervacija.koda in s for s in sporocila), sporocila)

    def test_vec_gostov_kot_sedezev_se_ne_shrani(self):
        self.client.force_login(self.gost)
        odgovor = self.rezerviraj(stevilo_gostov=5)  # Šank 1 ima 4 sedeže

        self.assertEqual(odgovor.status_code, 200)
        self.assertFalse(Rezervacija.objects.exists())
        self.assertIn('stevilo_gostov', odgovor.context['form'].errors)

    def test_iste_mize_ni_mogoce_rezervirati_dvakrat(self):
        drugi = User.objects.create_user('drugi', password='geslo-za-teste-123')
        Rezervacija.objects.create(uporabnik=drugi, dogodek=self.dogodek, miza=self.miza)

        self.client.force_login(self.gost)
        odgovor = self.rezerviraj()

        self.assertEqual(odgovor.status_code, 200)
        self.assertEqual(Rezervacija.objects.count(), 1)
        self.assertIn('miza', odgovor.context['form'].errors)

    def test_miza_je_spet_prosta_po_preklicu_ali_zavrnitvi(self):
        drugi = User.objects.create_user('drugi', password='geslo-za-teste-123')
        for status in [Rezervacija.Status.PREKLICANA, Rezervacija.Status.ZAVRNJENA]:
            Rezervacija.objects.create(
                uporabnik=drugi, dogodek=self.dogodek, miza=self.miza, status=status
            )

        self.client.force_login(self.gost)
        self.rezerviraj()

        self.assertTrue(
            Rezervacija.objects.filter(uporabnik=self.gost, status=Rezervacija.Status.CAKA).exists()
        )

    def test_za_dogodek_ki_se_je_ze_zacel_rezervacija_ni_mogoca(self):
        mimo = Dogodek.objects.create(naslov='Včeraj', zacetek=timezone.now() - timedelta(hours=1))
        self.client.force_login(self.gost)

        odgovor = self.client.get(reverse('klub:rezerviraj', args=[mimo.pk]))
        self.assertRedirects(odgovor, mimo.get_absolute_url())

        self.rezerviraj(dogodek=mimo)
        self.assertFalse(Rezervacija.objects.exists())

    def test_neobjavljen_dogodek_vrne_404(self):
        osnutek = Dogodek.objects.create(
            naslov='Osnutek', zacetek=timezone.now() + timedelta(days=5), objavljen=False
        )
        self.client.force_login(self.gost)
        odgovor = self.client.get(reverse('klub:rezerviraj', args=[osnutek.pk]))
        self.assertEqual(odgovor.status_code, 404)

    def test_stran_dogodka_ima_gumb_rezerviraj_mizo(self):
        odgovor = self.client.get(self.dogodek.get_absolute_url())
        self.assertContains(odgovor, reverse('klub:rezerviraj', args=[self.dogodek.pk]))
        self.assertContains(odgovor, 'Rezerviraj mizo')

    def test_negativno_stevilo_gostov_pove_pravo_spodnjo_mejo(self):
        """Napaka #17: obrazec je izpisal, da mora biti vrednost vsaj 0."""
        self.client.force_login(self.gost)
        for stevilo in [0, -1]:
            odgovor = self.rezerviraj(stevilo_gostov=stevilo)
            self.assertEqual(
                odgovor.context['form'].errors['stevilo_gostov'],
                ['Poskrbite, da bo ta vrednost večja ali enaka 1.'],
            )
        self.assertFalse(Rezervacija.objects.exists())

    def test_po_rezervaciji_gost_pride_na_moje_rezervacije(self):
        self.client.force_login(self.gost)
        odgovor = self.rezerviraj()
        self.assertRedirects(odgovor, reverse('klub:moje_rezervacije'))


class AdministracijaRezervacijTest(PodatkiZaTeste):
    """Napaka #16: pravila za rezervacije veljajo tudi v administraciji."""

    def setUp(self):
        self.osebje = User.objects.create_superuser('osebje', password='geslo-za-teste-123')
        self.client.force_login(self.osebje)
        self.obstojeca = Rezervacija.objects.create(
            uporabnik=self.gost, dogodek=self.dogodek, miza=self.miza, stevilo_gostov=2
        )

    def dodaj_v_administraciji(self, **podatki):
        podatki = {
            'uporabnik': self.osebje.pk, 'dogodek': self.dogodek.pk, 'miza': self.vip.pk,
            'stevilo_gostov': 2, 'opomba': '', 'status': Rezervacija.Status.CAKA, **podatki,
        }
        return self.client.post(reverse('admin:klub_rezervacija_add'), podatki)

    def test_iste_mize_ni_mogoce_rezervirati_dvakrat(self):
        odgovor = self.dodaj_v_administraciji(miza=self.miza.pk)

        self.assertEqual(odgovor.status_code, 200)
        self.assertIn('miza', odgovor.context['adminform'].form.errors)
        self.assertEqual(Rezervacija.objects.count(), 1)

    def test_preklicana_rezervacija_mize_ne_zasede(self):
        self.obstojeca.status = Rezervacija.Status.PREKLICANA
        self.obstojeca.save()

        self.dodaj_v_administraciji(miza=self.miza.pk)

        self.assertEqual(Rezervacija.objects.count(), 2)

    def test_vec_gostov_kot_sedezev_se_ne_shrani(self):
        odgovor = self.dodaj_v_administraciji(stevilo_gostov=20)  # VIP 1 ima 8 sedežev

        self.assertEqual(odgovor.status_code, 200)
        self.assertIn('stevilo_gostov', odgovor.context['adminform'].form.errors)
        self.assertEqual(Rezervacija.objects.count(), 1)

    def test_obstojeco_rezervacijo_se_da_urediti(self):
        """Rezervacija ne sme sama sebi zasesti mize."""
        odgovor = self.client.post(
            reverse('admin:klub_rezervacija_change', args=[self.obstojeca.pk]),
            {
                'uporabnik': self.gost.pk, 'dogodek': self.dogodek.pk, 'miza': self.miza.pk,
                'stevilo_gostov': 4, 'opomba': '', 'status': Rezervacija.Status.POTRJENA,
            },
        )
        self.assertRedirects(odgovor, reverse('admin:klub_rezervacija_changelist'))
        self.obstojeca.refresh_from_db()
        self.assertEqual(self.obstojeca.status, Rezervacija.Status.POTRJENA)


class MojeRezervacijeTest(PodatkiZaTeste):
    """Z4 (#6): pregled, urejanje in preklic lastnih rezervacij."""

    def setUp(self):
        self.rezervacija = Rezervacija.objects.create(
            uporabnik=self.gost, dogodek=self.dogodek, miza=self.miza, stevilo_gostov=2
        )
        self.tuj = User.objects.create_user('tuj', password='geslo-za-teste-123')
        self.tuja = Rezervacija.objects.create(
            uporabnik=self.tuj, dogodek=self.dogodek, miza=self.vip, stevilo_gostov=6
        )
        self.client.force_login(self.gost)

    def uredi(self, rezervacija, **podatki):
        podatki = {'stevilo_gostov': 3, 'opomba': 'Pridemo kasneje', **podatki}
        return self.client.post(reverse('klub:uredi_rezervacijo', args=[rezervacija.pk]), podatki)

    def preklici(self, rezervacija):
        return self.client.post(reverse('klub:preklici_rezervacijo', args=[rezervacija.pk]))

    def test_neprijavljen_uporabnik_gre_na_prijavo(self):
        self.client.logout()
        url = reverse('klub:moje_rezervacije')
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_gost_vidi_samo_svoje_rezervacije(self):
        odgovor = self.client.get(reverse('klub:moje_rezervacije'))
        self.assertContains(odgovor, self.rezervacija.koda)
        self.assertNotContains(odgovor, self.tuja.koda)

    def test_v_glavi_je_povezava_moje_rezervacije(self):
        odgovor = self.client.get(reverse('klub:program'))
        self.assertContains(odgovor, reverse('klub:moje_rezervacije'))

    def test_gost_spremeni_stevilo_gostov_in_opombo(self):
        odgovor = self.uredi(self.rezervacija, stevilo_gostov=4, opomba='Pridemo kasneje')

        self.assertRedirects(odgovor, reverse('klub:moje_rezervacije'))
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.stevilo_gostov, 4)
        self.assertEqual(self.rezervacija.opomba, 'Pridemo kasneje')
        self.assertEqual(self.rezervacija.miza, self.miza)

    def test_pri_urejanju_velja_omejitev_sedezev(self):
        odgovor = self.uredi(self.rezervacija, stevilo_gostov=5)  # Šank 1 ima 4 sedeže

        self.assertEqual(odgovor.status_code, 200)
        self.assertIn('stevilo_gostov', odgovor.context['form'].errors)
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.stevilo_gostov, 2)

    def test_mize_pri_urejanju_ni_mogoce_zamenjati(self):
        self.uredi(self.rezervacija, miza=self.vip.pk)
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.miza, self.miza)

    def test_preklic_sprosti_mizo(self):
        odgovor = self.preklici(self.rezervacija)

        self.assertRedirects(odgovor, reverse('klub:moje_rezervacije'))
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.status, Rezervacija.Status.PREKLICANA)
        self.assertIn(self.miza, self.dogodek.proste_mize())

    def test_preklic_ni_mogoc_z_get(self):
        odgovor = self.client.get(reverse('klub:preklici_rezervacijo', args=[self.rezervacija.pk]))
        self.assertEqual(odgovor.status_code, 405)
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.status, Rezervacija.Status.CAKA)

    def test_tuje_rezervacije_ni_mogoce_urejati_ali_preklicati(self):
        uredi = self.client.get(reverse('klub:uredi_rezervacijo', args=[self.tuja.pk]))
        self.assertEqual(uredi.status_code, 404)
        self.assertEqual(self.uredi(self.tuja).status_code, 404)
        self.assertEqual(self.preklici(self.tuja).status_code, 404)

        self.tuja.refresh_from_db()
        self.assertEqual(self.tuja.stevilo_gostov, 6)
        self.assertEqual(self.tuja.status, Rezervacija.Status.CAKA)

    def test_preklicane_rezervacije_ni_mogoce_urejati(self):
        self.rezervacija.status = Rezervacija.Status.PREKLICANA
        self.rezervacija.save()

        odgovor = self.uredi(self.rezervacija)

        self.assertRedirects(odgovor, reverse('klub:moje_rezervacije'))
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.stevilo_gostov, 2)

    def test_rezervacije_za_dogodek_ki_je_mimo_ni_mogoce_spreminjati(self):
        self.dogodek.zacetek = timezone.now() - timedelta(hours=1)
        self.dogodek.save()

        self.uredi(self.rezervacija)
        self.preklici(self.rezervacija)

        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.stevilo_gostov, 2)
        self.assertEqual(self.rezervacija.status, Rezervacija.Status.CAKA)


class VhodTest(PodatkiZaTeste):
    """Z6 (#8): varnostnik na vhodu poišče rezervacijo po kodi in označi prihod."""

    def setUp(self):
        self.rezervacija = Rezervacija.objects.create(
            uporabnik=self.gost, dogodek=self.dogodek, miza=self.miza, stevilo_gostov=3
        )
        self.osebje = User.objects.create_user('varnostnik', password='geslo-za-teste-123', is_staff=True)

    def isci(self, koda):
        return self.client.get(reverse('klub:vhod'), {'koda': koda})

    def oznaci(self, akcija, rezervacija=None):
        rezervacija = rezervacija or self.rezervacija
        return self.client.post(
            reverse('klub:vhod_oznaci', args=[rezervacija.pk]), {'akcija': akcija}
        )

    def test_neprijavljen_uporabnik_gre_na_prijavo(self):
        url = reverse('klub:vhod')
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_uporabnik_brez_pravic_osebja_ne_pride_na_stran(self):
        self.client.force_login(self.gost)
        url = reverse('klub:vhod')
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_gost_ne_more_oznaciti_prihoda(self):
        self.client.force_login(self.gost)
        odgovor = self.oznaci('prihod')
        self.assertEqual(odgovor.status_code, 302)
        self.assertTrue(odgovor['Location'].startswith(reverse('login')))
        self.rezervacija.refresh_from_db()
        self.assertIsNone(self.rezervacija.prihod)

    def test_osebje_najde_rezervacijo_po_kodi(self):
        self.client.force_login(self.osebje)
        # Varnostnik kodo pogosto vpiše z malimi črkami ali s presledkom.
        odgovor = self.isci(f' {self.rezervacija.koda.lower()} ')

        self.assertEqual(odgovor.context['rezervacija'], self.rezervacija)
        self.assertContains(odgovor, 'gost')
        self.assertContains(odgovor, 'Šank 1')
        self.assertContains(odgovor, 'Polnočni petek')

    def test_neznana_koda_pove_da_rezervacije_ni(self):
        self.client.force_login(self.osebje)
        odgovor = self.isci('ZZZZZZ')
        self.assertIsNone(odgovor.context['rezervacija'])
        self.assertContains(odgovor, 'Rezervacije s kodo ZZZZZZ ni.')

    def test_osebje_potrdi_rezervacijo(self):
        self.client.force_login(self.osebje)
        odgovor = self.oznaci('potrdi')

        self.assertRedirects(
            odgovor, f"{reverse('klub:vhod')}?koda={self.rezervacija.koda}", fetch_redirect_response=False
        )
        self.rezervacija.refresh_from_db()
        self.assertEqual(self.rezervacija.status, Rezervacija.Status.POTRJENA)

    def test_prihod_zapise_uro_in_rezervacijo_potrdi(self):
        self.client.force_login(self.osebje)
        self.oznaci('prihod')

        self.rezervacija.refresh_from_db()
        self.assertIsNotNone(self.rezervacija.prihod)
        self.assertEqual(self.rezervacija.status, Rezervacija.Status.POTRJENA)
        ura = timezone.localtime(self.rezervacija.prihod).strftime('%H.%M')
        self.assertContains(self.isci(self.rezervacija.koda), f'Prihod ob {ura}')

    def test_gumba_delata_samo_prek_post(self):
        self.client.force_login(self.osebje)
        odgovor = self.client.get(reverse('klub:vhod_oznaci', args=[self.rezervacija.pk]))
        self.assertEqual(odgovor.status_code, 405)

    def test_preklicani_rezervaciji_prihoda_ni_mogoce_oznaciti(self):
        self.rezervacija.status = Rezervacija.Status.PREKLICANA
        self.rezervacija.save()
        self.client.force_login(self.osebje)

        self.oznaci('prihod')

        self.rezervacija.refresh_from_db()
        self.assertIsNone(self.rezervacija.prihod)
        self.assertEqual(self.rezervacija.status, Rezervacija.Status.PREKLICANA)

    def test_povezava_vhod_je_v_glavi_samo_za_osebje(self):
        self.client.force_login(self.gost)
        self.assertNotContains(self.client.get(reverse('klub:program')), reverse('klub:vhod'))
        self.client.force_login(self.osebje)
        self.assertContains(self.client.get(reverse('klub:program')), reverse('klub:vhod'))


class IzbiraMizeNaTlorisuTest(PodatkiZaTeste):
    """Klik na mizo na strani dogodka odpre obrazec, v katerem je ta miza že izbrana."""

    def obrazec(self, miza):
        self.client.force_login(self.gost)
        url = reverse('klub:rezerviraj', args=[self.dogodek.pk])
        return self.client.get(f'{url}?miza={miza}')

    def test_miza_iz_povezave_je_ze_izbrana(self):
        odgovor = self.obrazec(self.vip.pk)
        self.assertEqual(odgovor.context['form'].initial.get('miza'), self.vip.pk)

    def test_zasedena_ali_neveljavna_miza_ni_izbrana(self):
        drugi = User.objects.create_user('drugi', password='geslo-za-teste-123')
        Rezervacija.objects.create(uporabnik=drugi, dogodek=self.dogodek, miza=self.vip)

        for vrednost in [self.vip.pk, 9999, 'abc']:
            odgovor = self.obrazec(vrednost)
            self.assertIsNone(odgovor.context['form'].initial.get('miza'), vrednost)

    def test_mize_na_strani_dogodka_vodijo_na_obrazec(self):
        odgovor = self.client.get(self.dogodek.get_absolute_url())
        url = reverse('klub:rezerviraj', args=[self.dogodek.pk])
        self.assertContains(odgovor, f'{url}?miza={self.vip.pk}')
