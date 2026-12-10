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

    def test_po_rezervaciji_gost_pride_na_moje_rezervacije(self):
        self.client.force_login(self.gost)
        odgovor = self.rezerviraj()
        self.assertRedirects(odgovor, reverse('klub:moje_rezervacije'))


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
