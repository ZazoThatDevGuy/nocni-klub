# Polnoč: MSP in uporabniške zgodbe

## Tema

Polnoč je spletna aplikacija za nočni klub. Gostje v njej vidijo program in rezervirajo mizo, osebje pa ureja dogodke in rezervacije.

V veliko klubih se mize še vedno rezervirajo po telefonu ali prek sporočil na družbenih omrežjih, kjer na koncu nihče nima pravega pregleda, katera miza je že obljubljena in komu. Potem pride do zmede. Ista miza čaka dve skupini, gost pa do prihoda pogosto sploh ne ve, ali ima rezervacijo.

## Kdo jo uporablja

| Uporabnik | Kaj dela v aplikaciji |
|-----------|-----------------------|
| Obiskovalec brez računa | Gleda program in izvajalce. |
| Gost s prijavo | Rezervira mizo za dogodek in jo pozneje uredi ali prekliče. |
| Osebje kluba (`is_staff`) | V administraciji ureja dogodke in mize ter potrjuje rezervacije. |

## Podatkovni model

```
Izvajalec  >──<  Dogodek  ──<  Rezervacija  >──  Miza
 (DJ, bend)   M:N         1:N               N:1
                                   │
                                   N:1
                                   │
                               User (Django)
```

Dogodek ima naslov, opis, začetek, ceno vstopnice in kapaciteto. Zraven je še kljukica objavljen, s katero osebje skrije osnutke, dokler program za tisti večer ni dokončen. Izvajalci so v svoji tabeli. Isti DJ namreč igra na več večerih, na enem večeru pa jih lahko igra tudi več, zato je med dogodkom in izvajalcem povezava M:N.

Miza ima oznako (npr. VIP 1), cono, število sedežev in minimalno porabo. Rezervacija poveže gosta, dogodek in mizo ter hrani še število gostov, opombo, status in kodo, ki jo gost pokaže na vhodu. Statusi so štirje: čaka, potrjena, zavrnjena in preklicana. Miza je zasedena samo pri prvih dveh.

## MSP

Navodila dovolijo največ tri glavne funkcionalnosti, zato ima prva različica tele:

1. Program dogodkov, ki ga vidi vsak obiskovalec.
2. Rezervacija mize za prijavljene goste, skupaj s pregledom, urejanjem in preklicem (CRUD).
3. Urejanje vsega v Django administraciji za osebje.

Če ostane čas, pride zraven še stran za vhod, kjer varnostnik vpiše kodo z gostove rezervacije in z enim klikom označi, da je gost prišel. To ni nujno.

## Uporabniške zgodbe

### Z1: Program dogodkov

Kot obiskovalec želim videti seznam prihajajočih dogodkov, da lahko izberem večer, ki ga želim obiskati.

- Prikažejo se samo objavljeni dogodki, ki se še niso začeli, urejeni po datumu.
- Pri vsakem dogodku piše naslov, dan in ura, cena vstopnice in kdo igra.
- Če ni nobenega dogodka, stran to jasno napiše.
- Na strani dogodka je opis in seznam miz, ki so za ta večer še proste.

### Z2: Uporabniški račun

Kot obiskovalec želim ustvariti račun in se prijaviti, da lahko rezerviram mizo.

- Za registracijo sta dovolj uporabniško ime in geslo. Po registraciji je uporabnik že prijavljen.
- Gesli, ki se ne ujemata, registracija zavrne.
- Prijavljen uporabnik vidi svoje ime v glavi strani in se lahko odjavi.
- Pri napačnem geslu se izpiše napaka in uporabnik ostane neprijavljen.

### Z3: Rezervacija mize

Kot gost želim rezervirati mizo za izbran dogodek, da imam ob prihodu zagotovljen prostor.

- Rezervacijo lahko naredi samo prijavljen uporabnik. Neprijavljenega aplikacija pošlje na prijavo.
- Število gostov ne sme biti večje od števila sedežev pri mizi, drugače se pokaže napaka.
- Iste mize ni mogoče rezervirati dvakrat za isti dogodek. Izjema je, če je prejšnja rezervacija preklicana ali zavrnjena.
- Za dogodek, ki se je že začel, rezervacija ni mogoča.
- Po uspešni rezervaciji gost vidi kodo za vhod, rezervacija pa ima status čaka.

### Z4: Moje rezervacije

Kot gost želim na enem mestu urejati svoje rezervacije, da lahko spremenim načrte brez klica v klub.

- Na strani Moje rezervacije gost vidi samo svoje rezervacije.
- Gost lahko spremeni število gostov in opombo. Pri tem veljajo ista pravila kot pri novi rezervaciji.
- Gost lahko rezervacijo prekliče in miza je potem za ta dogodek spet prosta.
- Do tuje rezervacije uporabnik ne pride, stran vrne napako 404.

### Z5: Upravljanje kluba

Kot osebje kluba želim v administraciji urejati dogodke, izvajalce, mize in rezervacije, da je program na strani vedno ažuren.

- Vsi štirje modeli so registrirani v administraciji.
- Rezervacije se dajo filtrirati po dogodku in statusu, iskati pa po kodi za vhod.
- Seznam dogodkov kaže datum in ali je dogodek objavljen.
- Več izbranih rezervacij lahko osebje potrdi ali zavrne naenkrat.

### Z6: Vhod (dodatno)

Kot varnostnik na vhodu želim poiskati rezervacijo po kodi in označiti prihod, da goste z rezervacijo hitro spustim noter.

- Stran vidi samo osebje.
- Po vnosu kode se pokaže rezervacija ali sporočilo, da take kode ni.
- Ob rezervaciji sta gumba za potrditev in za prihod gosta.
- Ko je prihod označen, je ob rezervaciji vidna ura prihoda.
