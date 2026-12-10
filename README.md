# Polnoč

Spletna aplikacija za nočni klub, narejena v Djangu. Obiskovalci v njej pogledajo program in rezervirajo mizo. Osebje kluba ureja dogodke in mize ter potrjuje rezervacije.

Kaj gre v prvo različico (MSP), kako je sestavljen podatkovni model in vse uporabniške zgodbe s kriteriji sprejema, je zapisano v [docs/msp-in-uporabniske-zgodbe.md](docs/msp-in-uporabniske-zgodbe.md).

## Ekipa

| Ime | GitHub | Prispevki |
|-----|--------|-----------|
| Andraž Krmelj | @ZazoThatDevGuy | Postavitev projekta in zapis MSP (#1), podatkovni model in administracija (#10), program dogodkov in videz strani (#11), registracija in prijava (#12), dokumentacija po sprintu 1 (#13), prenova videza in izbira mize s klikom (#21), poročilo |
| Herman Dečman | @Hermanikkk | Pregled in združitev PR-jev iz sprinta 1 (#10, #11, #12, #13), rezervacija mize (#14), moje rezervacije (#15), testi in preverjanje s popravkoma napak #16 in #17 (#18), vhod za osebje (#19) |

### Vloge

Po vsakem sprintu vloge zamenjava. Ker sva samo dva, ima vsak po več vlog.

| Sprint | Andraž Krmelj | Herman Dečman |
|--------|---------------|---------------|
| Sprint 1 | koordinator, skrbnik repozitorija, programer, podatkovni modeler | preizkuševalec in zapisnikar |
| Sprint 2 | preizkuševalec in zapisnikar | koordinator, skrbnik repozitorija, programer |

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

Po sprintu 1, ko so združeni #10, #11 in #12, deluje tole:

- program dogodkov in stran posameznega dogodka s prostimi mizami po conah,
- registracija, prijava in odjava,
- administracija za dogodke, izvajalce, mize in rezervacije, kjer osebje rezervacije tudi potrjuje ali zavrača,
- ukaz `napolni_demo` za testne podatke.

V sprintu 2, ko so združeni #14, #15, #18 in #19, je prišlo še tole:

- rezervacija proste mize za prijavljene goste, s kodo za vhod (#5),
- Moje rezervacije, kjer gost rezervacijo uredi ali prekliče (#6),
- avtomatski testi in pravila za rezervacije, ki veljajo tudi v administraciji (#7),
- stran Vhod za osebje, kjer varnostnik poišče rezervacijo po kodi, jo potrdi in označi prihod gosta (#8).

Na koncu sprinta 2 je s #21 prišel še nov videz strani z animacijami (#20). Klik na mizo na strani dogodka zdaj odpre obrazec, v katerem je ta miza že izbrana. Kdor ima v sistemu izklopljene animacije, dobi stran brez gibanja.

## Znane omejitve

- Pri urejanju rezervacije mize ni mogoče zamenjati. Gost mora rezervacijo preklicati in narediti novo.
- Stran Vhod ne opozori, če je rezervacija za drug večer. Varnostnik mora sam pogledati datum dogodka na kartici.
- Plačila ni, potrdila rezervacije po e-pošti tudi ne.
- Pozabljenega gesla ni mogoče ponastaviti.
- Kapaciteta dogodka je samo podatek na strani. Aplikacija ne šteje, koliko ljudi je že notri.
- Pisave se nalagajo z Google Fonts. Brez interneta stran deluje, a z navadno pisavo.

## Potek dela

Naloge so v zavihku Issues, tabla Kanban pa je na <https://github.com/users/ZazoThatDevGuy/projects/1>. Stolpci na tabli so Backlog, Za narediti, V delu, V pregledu in Končano. Vsak sprint ima svoj milestone (Sprint 1 in Sprint 2).

Za vsako nalogo se odpre svoja veja `feature/...`. V `main` gre koda samo prek pull requesta, ki ga pregleda in združi drugi član ekipe, ne tisti, ki je kodo napisal. V sprintu 2 se to pravilo ni izšlo, več o tem v retrospektivi po sprintu 2.

### Retrospektiva po sprintu 1 (10. 12. 2026)

Najbolj se je obneslo, da so bili MSP in uporabniške zgodbe zapisani pred prvo vrstico kode. Kriteriji sprejema so potem služili kot seznam za preverjanje, zato je bilo pri vsakem PR-ju jasno, kdaj je naloga končana. Naloge so bile dovolj majhne, da je vsaka zgodba dobila svoj PR.

Upočasnili sta naju dve stvari. Datoteka z učiteljevimi navodili je po nesreči prišla v prvi commit, čeprav je bila zapisana v `.gitignore`. Windows je črko č v imenu datoteke shranil kot dva znaka, pravilo pa je imelo enega, zato se nista ujemala. Zdaj `.gitignore` izključi vse datoteke `.docx` v korenu mape.

Druga stvar so PR-ji iz sprinta 1. Vsak rabi kodo prejšnjega, zato so zloženi drug na drugega in jih je treba združiti po vrsti: #10, #11 in nato #12.

Dogovor za sprint 2: preden kdo začne novo nalogo, posodobi `main` in šele iz njega naredi novo vejo. Če nova naloga rabi kodo iz odprtega PR-ja, najprej pregledava in združiva tisti PR.

### Retrospektiva po sprintu 2 (10. 12. 2026)

Dobro se je obneslo preverjanje. Testi in ročni preizkusi so našli dve napaki, ki ju pri pisanju kode ni nihče opazil. Administracija je dovolila dvojno rezervacijo iste mize (#16), obrazec pa je pri negativnem številu gostov napisal napačno spodnjo mejo (#17). Za vsako je nastal issue z oznako `napaka`, popravek pa ima test, ki pred popravkom pade. Razdelek Kako preveriti v opisu PR-ja je bil tudi tokrat uporaben.

Dogovora iz sprinta 1 se sprint 2 ni držal. PR-ji #14, #15, #18 in #19 so spet zloženi drug na drugega, ker je vsaka naloga rabila kodo iz prejšnjega odprtega PR-ja. Dodatna naloga #8 se je začela, preden so bili #5, #6 in #7 zaprti, čeprav issue pravi drugače. Prenova videza (#21) je zato morala čakati, da so bili vsi štirje združeni.

Večja težava je pregled. Noben PR iz sprinta 2 ni dobil pregleda na GitHubu: #14, #15, #18 in #19 je združil kar račun, ki jih je odprl, #21 prav tako. To je v nasprotju s pravilom iz razdelka Potek dela.

Dogovor za naprej: nova naloga, ki rabi kodo iz drugega PR-ja, se začne šele, ko je tisti PR združen v `main`. PR združi samo nekdo, ki ga ni odprl, in v pregledu zapiše, kaj je preizkusil.

## Preverjanje

### Avtomatski testi

Testi so v `klub/tests.py`. Zaženeš jih z:

```bash
python manage.py test
```

Testov je 49 in vsi uspejo. Pokrivajo program dogodkov, uporabniški račun, kodo za vhod in proste mize, rezervacijo mize, moje rezervacije, pravila za rezervacije v administraciji, stran Vhod in izbiro mize s klikom na tlorisu.

Testi za kodo iz sprinta 1 so nastali, ko je bila koda že narejena, zato pri prvem zagonu niso mogli pasti. Da res kaj preverjajo, je bilo preizkušeno tako, da je bila koda za hip namenoma pokvarjena. Brez filtra `objavljen` v programu, s statusom zavrnjena med aktivnimi in brez prijave po registraciji je vsakič padel pravi test.

### Ročni preizkusi

Preizkusi iz sprinta 1 so bili samo ročni. V sprintu 2 je bila ročno preizkušena še cela pot gosta (registracija, rezervacija, urejanje in preklic) in administracija.

| Preizkus | Kdo | Pričakovano | Dejansko |
|----------|-----|-------------|----------|
| Program pokaže samo objavljene prihodnje dogodke | Andraž Krmelj | Osnutek in pretekli dogodek se ne pokažeta | Pokažejo se samo štirje prihodnji dogodki |
| Rezervirana miza izgine s seznama prostih | Andraž Krmelj | Ko ima VIP 1 rezervacijo, je ni več med prostimi | VIP 1 izgine, po preklicu rezervacije se vrne |
| Neobjavljen ali neobstoječ dogodek | Andraž Krmelj | Napaka 404 | 404 |
| Registracija | Andraž Krmelj | Po registraciji je uporabnik prijavljen | Prijavljen, v glavi je uporabniško ime |
| Prijava z napačnim geslom | Andraž Krmelj | Napaka, uporabnik ni prijavljen | Izpiše se napaka, uporabnik ni prijavljen |
| Odjava prek navadne povezave (GET) | Andraž Krmelj | Odjava ni dovoljena | Strežnik vrne 405, odjava dela samo z gumbom |
| Akcija Potrdi v administraciji | Andraž Krmelj | Status rezervacije je potrjena | Potrjena |
| Videz strani Program | Andraž Krmelj | Naslov in besedilo pod njim se ne prekrivata | Črka g v naslovu je prekrivala besedilo. Po večjem razmiku je ponovni pregled v redu. |
| Ime meseca v programu | Andraž Krmelj | Mesec z malo začetnico (dec) | Izpisal se je Dec. Popravek v CSS, ponovni pregled v redu. |
| Neprijavljen klikne Rezerviraj mizo | Herman Dečman | Prijava, potem nazaj na obrazec | Preusmeri na prijavo, po prijavi vrne na obrazec |
| Rezervacija z več gosti, kot je sedežev (Šank 3, 5 gostov) | Herman Dečman | Napaka, nič se ne shrani | »Za mizo Šank 3 je največ 2 gostov.«, rezervacije ni |
| Uspešna rezervacija | Herman Dečman | Gost vidi kodo, status čaka | Sporočilo s kodo, v Mojih rezervacijah status Čaka na potrditev |
| Rezervirana miza na strani dogodka | Herman Dečman | Ni več med prostimi | Ni več med prostimi |
| Moje rezervacije z dvema računoma | Herman Dečman | Vsak vidi samo svoje | Vsak vidi samo svoje |
| Urejanje z več gosti, kot je sedežev | Herman Dečman | Napaka, rezervacija ostane ista | Napaka, miza je zaklenjena, nič se ne spremeni |
| Urejanje števila gostov in opombe | Herman Dečman | Spremembe se shranijo | Shranjeno, sporočilo o posodobitvi |
| Preklic | Herman Dečman | Status preklicana, miza spet prosta | Preklicana, miza je spet med prostimi |
| Tuja rezervacija (`/rezervacije/1/uredi/` kot drug uporabnik) | Herman Dečman | 404 | 404 |
| Moje rezervacije na telefonu (390 px) | Herman Dečman | Nič se ne prekriva | V redu |
| Dvojna rezervacija iste mize v administraciji | Herman Dečman | Napaka, rezervacija se ne shrani | Shranila se je, tudi z 20 gosti pri mizi s 6 sedeži. Napaka #16, pravili sta zdaj v `Rezervacija.clean()`. Ponovni preizkus v redu. |
| Negativno število gostov | Herman Dečman | Napaka, da mora biti vsaj 1 gost | Napaka je pisala, da mora biti vsaj 0. Napaka #17, popravek v obrazcu. Ponovni preizkus v redu. |
| Shranjevanje dogodka z rezervacijami v administraciji | Herman Dečman | Rezervacija ne zasede mize sama sebi | Shrani se brez napake |
| Vhod kot navaden uporabnik | Herman Dečman | Prijava z obvestilom, da račun nima dostopa | Tako je |
| Vhod: koda z malimi črkami | Herman Dečman | Najde rezervacijo | Najde jo |
| Vhod: Gost je prišel | Herman Dečman | Ura prihoda, status potrjena, gumbov ni več | Tako je. Prazen obrazec je pod uro pustil prazen prostor, popravljeno v predlogi. |
| Vhod: preklicana rezervacija in neznana koda | Herman Dečman | Brez gumbov oziroma sporočilo, da kode ni | Tako je |
| Vhod na telefonu (390 px) | Herman Dečman | Nič se ne prekriva | V redu |
| Klik na mizo Šank 2 na strani dogodka | Andraž Krmelj | Obrazec z že izbrano mizo Šank 2 | Po prijavi se odpre obrazec, izbran je Šank 2 |
| Privzeto število gostov v obrazcu | Andraž Krmelj | Polje predlaga 2 gosta | Polje je bilo prazno, privzeta vrednost se je izgubila pri popravku #17. Popravek v obrazcu (#21), ponovni preizkus v redu. |
| Predogled vstopnice: 6 gostov pri mizi s 4 sedeži | Andraž Krmelj | Odvečni gostje rdeče, strežnik rezervacijo zavrne | Štiri zlate in dve rdeči luči, napaka »Za mizo Šank 2 je največ 4 gostov.« |
| Nova rezervacija po prenovi | Andraž Krmelj | Vstopnica se pokaže v Mojih rezervacijah, koda se obrne | Tako je, obvestilo s kodo ostane, dokler ga ne zapreš |
| Preklic po prenovi | Andraž Krmelj | Vstopnica odplava, status preklicana | Tako je |
| Vhod po prenovi: Gost je prišel | Andraž Krmelj | Žig z uro prihoda na vstopnici | Žig »Prihod ob 19.24« |
| Program po prenovi na telefonu (390 px) | Andraž Krmelj | Nič se ne prekriva | Ura nad naslovom, cena pod večerom, v redu |

## Ideje za naslednjo različico

- plačilo vstopnice ali minimalne porabe že ob rezervaciji,
- potrdilo po e-pošti s QR kodo za vhod,
- pravi tloris kluba, kjer so mize narisane tako, kot stojijo v prostoru,
- pregled zasedenosti miz po večerih za vodstvo kluba.
