# Polnoč

Spletna aplikacija za nočni klub, narejena v Djangu. Obiskovalci v njej pogledajo program in rezervirajo mizo. Osebje kluba ureja dogodke in mize ter potrjuje rezervacije.

Kaj gre v prvo različico (MSP), kako je sestavljen podatkovni model in vse uporabniške zgodbe s kriteriji sprejema, je zapisano v [docs/msp-in-uporabniske-zgodbe.md](docs/msp-in-uporabniske-zgodbe.md).

## Ekipa

| Ime | GitHub | Vloge | Prispevki |
|-----|--------|-------|-----------|
| ______ | @ZazoThatDevGuy | ______ | ______ |
| ______ | ______ | ______ | ______ |

## Zagon

Rabiš Python 3.12 ali novejši in Git.

```bash
git clone https://github.com/ZazoThatDevGuy/nocni-klub.git
cd nocni-klub
python -m venv .venv
```

Aktiviraj virtualno okolje:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

Potem namesti odvisnosti in zaženi strežnik:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py napolni_demo      # testni podatki
python manage.py createsuperuser   # račun za administracijo
python manage.py runserver
```

Ukaz `napolni_demo` lahko zaženeš večkrat. Datume dogodkov vsakič postavi od naslednjega petka naprej.

Stran je potem na <http://127.0.0.1:8000/>, administracija pa na <http://127.0.0.1:8000/admin/>.

## Kaj deluje

______ (dopolnimo ob koncu sprinta 2)

## Znane omejitve

______

## Potek dela

Naloge so v zavihku Issues, tabla Kanban pa v zavihku Projects. Stolpci na tabli so Backlog, Za narediti, V delu, V pregledu in Končano. Vsak sprint ima svoj milestone (Sprint 1 in Sprint 2).

Za vsako nalogo se odpre svoja veja `feature/...`. V `main` gre koda samo prek pull requesta, ki ga pregleda in združi drugi član ekipe, ne tisti, ki je kodo napisal.

Kako je to šlo v praksi: ______

## Preverjanje

| Preizkus | Kdo | Pričakovano | Dejansko |
|----------|-----|-------------|----------|
| ______ | ______ | ______ | ______ |

## Ideje za naslednjo različico

______
