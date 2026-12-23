# Kurirska služba

Studentski projekat iz predmeta **Razvoj softvera**, akademska 2026/2027.

**Autor:** Nikola Stanimirović
**Repozitorijum:** https://github.com/nikolastanimirovicnizda-droid/kurirska-sluzba

## O aplikaciji

Veb aplikacija za kurirsku službu koja pokriva ceo put pošiljke: klijent kreira pošiljku i plaća dostavu, dispečer je odobrava i dodeljuje kuriru, a kurir je preuzima, dostavlja i beleži ishod dostave. Aplikacija računa cenu dostave iz cenovnika i zone primaoca, vodi istoriju statusa svake pošiljke i prati otkupninu od naplate kod primaoca do isplate pošiljaocu.

**Problem koji rešava:** bez sistema, kurirska služba pošiljke, statuse i novac prati ručno, pa se gube podaci o tome gde je pošiljka, ko je za nju zadužen i da li je naplaćena. Aplikacija sve to drži na jednom mestu, sa pravilima koja sprečavaju nedozvoljene radnje (npr. dostavu bez preuzimanja ili preopterećenje kurira).

### Korisnici (uloge)

| Uloga | Šta radi u aplikaciji |
|---|---|
| **Klijent** (pošiljalac) | kreira pošiljku sa jednim ili više paketa, pregleda svoje pošiljke i njihovu istoriju, briše pošiljku dok je nova, plaća račun |
| **Dispečer** | pregleda sve pošiljke uz filter po statusu, odobrava pošiljke, dodeljuje ih kuririma, otkazuje pošiljke pre preuzimanja, isplaćuje naplaćene otkupnine |
| **Kurir** | pregleda pošiljke koje su mu dodeljene i menja njihov status redom: preuzeta, u dostavi, isporučena ili neuspešna dostava |

## Realizovane funkcionalnosti

### Klijent
- prijava i odjava
- **kreiranje pošiljke**: primalac, mesto iz padajuće liste, tip dostave (Standard ili Ekspres), do tri paketa (težina, dimenzije, opis) i neobavezna otkupnina; cena se automatski računa iz cenovnika i doplate zone primaoca
- lista sopstvenih pošiljki sa statusom, cenom i statusom plaćanja
- detalji pošiljke: primalac, paketi, cela istorija statusa sa napomenama, račun i otkupnina
- brisanje pošiljke dok je u statusu „Kreirana” (uz stranicu za potvrdu)
- plaćanje računa posle odobrenja pošiljke (simulacija)

### Dispečer
- lista svih pošiljki sa **filterom po trenutnom statusu**
- odobravanje nove pošiljke
- dodela odobrene pošiljke kuriru, uz proveru **dnevnog limita nosivosti** kurira
- otkazivanje pošiljke pre preuzimanja, uz obavezan razlog
- pregled naplaćenih otkupnina i njihova isplata klijentu

### Kurir
- lista pošiljki koje su mu dodeljene i nisu završene
- promena statusa samo po dozvoljenom redosledu
- beleženje neuspešne dostave uz obavezan razlog; posle **3 neuspešne dostave** pošiljka automatski dobija status „Vraćena pošiljaocu”
- pri isporuci pošiljke sa otkupninom automatski se beleži naplata

### Ostalo
- zahtev za zaboravljenu lozinku (simulacija, bez slanja mejla)
- razumljiva poruka umesto greške „400 Bad Request” kada je forma zastarela (CSRF)

## Pokrivenost zahteva iz uputstva

| Zahtev | Gde je realizovan |
|---|---|
| **Create** | kreiranje pošiljke (pošiljka, primalac, paketi, istorija, račun, otkupnina); dodela kuriru; nov status u istoriji |
| **Read** | liste pošiljki (klijent, dispečer, kurir), detalji pošiljke, lista otkupnina |
| **Update** | odobravanje (pošiljka), plaćanje (račun), naplata i isplata (otkupnina) |
| **Delete** | brisanje pošiljke u statusu „Kreirana”, sa paketima, istorijom, računom, otkupninom i primaocem |
| Rad sa povezanim podacima | izbor mesta i tipa dostave pri kreiranju, izbor kurira pri dodeli, prikaz podataka kroz veze (pošiljka, primalac, mesto, zona) |
| Pretraga ili filtriranje | filter pošiljki po trenutnom statusu kod dispečera |
| Zaokružena poslovna funkcionalnost | kreiranje pošiljke: forma, provera pravila, obračun cene, upis u više tabela u jednoj transakciji, prikaz ishoda |

## Poslovna pravila

| Pravilo | Gde se proverava |
|---|---|
| Obavezni podaci o primaocu; mesto i tip dostave moraju postojati u bazi | `nova_posiljka` |
| Bar jedan paket; težina i dimenzije veće od 0; nijedna dimenzija preko 300 cm | `nova_posiljka` |
| Ukupna težina pošiljke najviše 30 kg (gornja granica cenovnika) | `nova_posiljka`, `pronadji_cenu` |
| Otkupnina, ako je uneta, veća od 0 i najviše 500.000 din | `nova_posiljka` |
| Cena = cena iz cenovnika (tip dostave i opseg težine) + doplata zone primaoca; iznos računa čuva se kao snimak cene | `nova_posiljka`, `pronadji_cenu` |
| Klijent vidi i menja samo svoje pošiljke | `moje_posiljke`, `detalji_posiljke`, `obrisi_posiljku`, `plati_racun` |
| Brisanje samo u statusu „Kreirana” | `obrisi_posiljku` |
| Račun se plaća tek posle odobrenja, i samo jednom | `plati_racun` |
| Odobrava se samo pošiljka u statusu „Kreirana” | `odobri_posiljku` |
| Dodeljuje se samo odobrena pošiljka; današnje opterećenje kurira + težina pošiljke ≤ dnevni limit | `dodeli_kuriru`, `opterecenje_kurira` |
| Otkazivanje samo pre preuzimanja (Kreirana, Odobrena, Dodeljena kuriru), uz obavezan razlog | `otkazi_posiljku` |
| Status se menja samo po dozvoljenom redosledu | `promeni_status`, `DOZVOLJENI_PRELAZI` |
| Neuspešna dostava zahteva razlog; posle 3 neuspeha pošiljka se vraća pošiljaocu | `promeni_status`, `MAX_POKUSAJA_DOSTAVE` |
| Kurir menja status samo pošiljki koje su njemu dodeljene | `promeni_status` |
| Isplaćuje se samo naplaćena otkupnina, i samo jednom | `isplati_otkupninu` |

Dozvoljeni prelazi statusa koje pravi kurir:

```
Dodeljena kuriru → Preuzeta → U dostavi → Isporučena
                                  ↓   ↑
                          Neuspešna dostava   (posle 3. neuspeha → Vraćena pošiljaocu)
```

Statuse „Kreirana”, „Odobrena”, „Dodeljena kuriru” i „Otkazana” postavljaju klijent i dispečer kroz svoje akcije.

## Tehnologije

| Tehnologija | Uloga |
|---|---|
| Python 3.14 | programski jezik |
| Flask | rute, obrada zahteva, sesija za prijavu |
| Jinja2 | HTML šabloni (nasleđivanje iz `base.html`) |
| Flask-SQLAlchemy (SQLAlchemy ORM) | modeli i rad sa bazom |
| MariaDB (XAMPP) + PyMySQL | relaciona baza i drajver za povezivanje |
| Flask-WTF (CSRFProtect) | zaštita formi od CSRF napada |
| Werkzeug | heširanje lozinki (`generate_password_hash`, `check_password_hash`) |
| python-dotenv | učitavanje tajnih podešavanja iz fajla `.env` |

## Struktura projekta

```
kurirska-sluzba/
├── app.py              rute, konfiguracija, pomoćne funkcije i CLI komande
├── models.py           SQLAlchemy modeli (15 tabela iz ER modela)
├── requirements.txt    spisak zavisnosti
├── .env.example        primer podešavanja (prava vrednost je u .env, koji nije u repozitorijumu)
├── templates/          Jinja2 šabloni (base.html, _navigacija.html i stranice)
├── static/stil.css     izgled aplikacije
└── docs/               evidencija provera i dokumentacija
```

## Modeli sistema

Dijagrami iz faze analize i modelovanja nalaze se u folderu `docs` (PNG za pregled i izvorni `.drawio` fajlovi):

| Dijagram | Fajl |
|---|---|
| Dijagram konteksta | `docs/dijagram_konteksta.png` |
| Dijagram tokova podataka, prvi nivo | `docs/dfd_nivo1.png` |
| Drugi nivo, 1. Obrada pošiljki | `docs/dfd_nivo2_1_obrada.png` |
| Drugi nivo, 2. Dostava pošiljki | `docs/dfd_nivo2_2_dostava.png` |
| Drugi nivo, 3. Finansijske transakcije | `docs/dfd_nivo2_3_finansije.png` |
| ER model | `docs/er_model.png` |

Dijagrami drugog nivoa prerađeni su posle primedbe na prvu verziju: dodati su dispečer (provera i odobravanje pošiljke, dodela kuriru) i kurir (preuzimanje i isporuka).

## Baza podataka i ER model

Baza je zasnovana na ER modelu iz faze modelovanja. Implementirano je **svih 15 tabela**:

| Celina | Tabele |
|---|---|
| Šifarnici | `status_posiljke`, `zona`, `mesto`, `tip_dostave`, `cenovnik` |
| Korisnici | `klijent`, `dispecer`, `kurir` |
| Pošiljke | `primalac`, `posiljka`, `paket`, `istorija_statusa`, `dodela` |
| Finansije | `racun`, `otkupnina` |

Napomene uz implementaciju:
- **Trenutni status** pošiljke nije kolona, već se izvodi iz poslednjeg zapisa u `istorija_statusa`, kako bi se sačuvala cela istorija i izbeglo ponavljanje podataka.
- **Iznos računa** se namerno čuva iako se može izračunati: to je snimak cene u trenutku izdavanja, da promena cenovnika ne bi menjala stare račune.
- `paket` ima složeni primarni ključ (`sifra_posiljke`, `sifra_paketa`); paketi se numerišu od 1 u okviru svake pošiljke.
- `otkupnina` kao primarni ključ koristi šifru pošiljke (veza 1:1), a `racun` ima jedinstven strani ključ ka pošiljci (veza 1:1).
- Ukupna težina pošiljke, poslednja dodela i broj neuspešnih dostava računaju se u modelu (`@property`) iz povezanih tabela.

ER model se u potpunosti poklapa sa implementiranom bazom.

## Usklađenost dijagrama i implementacije

Dijagrami tokova podataka izrađeni su pre implementacije i opisuju poslovni sistem kurirske službe. Aplikacija realizuje njihov osnovni tok (obrada pošiljki, dostava, finansijske transakcije), uz sledeće razlike:

- **Finansijska služba** nije poseban korisnik aplikacije; isplatu naplaćene otkupnine pošiljaocu beleži dispečer.
- **Otkazivanje pošiljke** vrši dispečer, pre preuzimanja; klijent može da obriše pošiljku dok je u statusu „Kreirana”.
- **Obaveštavanje primaoca i dogovor novog termina isporuke** nisu realizovani; posle neuspešne dostave kurir ponovo kreće u dostavu, a posle tri neuspešna pokušaja pošiljka se vraća pošiljaocu.
- **Broj pokušaja dostave** ne čuva se posebno, već se računa iz zapisa „Neuspešna dostava” u istoriji statusa.
- **Evidencije** sa dijagrama realizovane su kao tabele ER modela; pored njih postoje i tabele `paket`, `dodela`, `primalac`, `klijent`, `mesto` i `zona`.

## Pokretanje

Potrebno: **Python 3.14**, **XAMPP** (MariaDB) i **Git**. Komande su za Windows (PowerShell ili terminal u VS Code-u).

**1. Preuzimanje projekta i virtuelno okruženje**
```
git clone https://github.com/nikolastanimirovicnizda-droid/kurirska-sluzba.git
cd kurirska-sluzba
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**2. Baza i korisnik baze.** Pokrenuti MySQL u XAMPP kontrolnom panelu, otvoriti `http://localhost/phpmyadmin`, karticu **SQL**, i izvršiti (lozinku izabrati po želji):
```sql
CREATE DATABASE kurirska_sluzba CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'kurirska'@'localhost' IDENTIFIED BY 'izabrana_lozinka';
GRANT ALL PRIVILEGES ON kurirska_sluzba.* TO 'kurirska'@'localhost';
```

**3. Podešavanja.** Kopirati `.env.example` u novi fajl `.env` i upisati vrednosti:
```
SECRET_KEY=dugacak-nasumican-niz
DB_PASSWORD=izabrana_lozinka
```
Nasumičan ključ može da se dobije komandom `python -c "import secrets; print(secrets.token_hex(32))"`.

**4. Tabele i početni podaci**
```
flask --app app init-db
flask --app app primer-podaci
```
`primer-podaci` upisuje statuse, zone, mesta, tipove dostave, cenovnik i probne naloge.

**5. Pokretanje aplikacije**
```
flask --app app run --debug
```
Aplikacija je dostupna na adresi **http://127.0.0.1:5000**.

Za vraćanje baze na početno stanje: `flask --app app reset-db`, pa ponovo `flask --app app primer-podaci`. Komanda `reset-db` briše sve podatke.

### Probni nalozi

| Uloga | Korisničko ime | Lozinka |
|---|---|---|
| Klijent | `klijent` | `aleksandar11` |
| Klijent | `marija` | `marija123` |
| Dispečer | `dispecer` | `dispecer123` |
| Kurir (limit 100 kg) | `kurir` | `kurir123` |
| Kurir (limit 50 kg) | `petar` | `petar123` |

### Cenovnik iz početnih podataka

| Tip dostave | 0–2 kg | 2–5 kg | 5–30 kg |
|---|---|---|---|
| Standard | 350 din | 450 din | 700 din |
| Ekspres | 550 din | 700 din | 1000 din |

Doplata zone: Beograd 0 din, Vojvodina 150 din, Južna Srbija 250 din. Primer: Ekspres, 3,5 kg, primalac u Novom Sadu = 700 + 150 = 850 din.

## Izabrani obim, pojednostavljenja i ograničenja

- **Plaćanje računa je simulacija:** klik na dugme upisuje datum uplate; nema stvarnog platnog sistema.
- **Zaboravljena lozinka je simulacija:** zahtev se ne čuva i ne šalje; korisnik dobija samo potvrdu prijema.
- **Dostavu uvek plaća pošiljalac** (klijent); opcija da dostavu plati primalac nije realizovana.
- **Izmena pošiljke posle kreiranja nije realizovana;** klijent pošiljku može da obriše dok je nova i kreira ponovo.
- **Ponovna dodela drugom kuriru posle neuspešne dostave nije realizovana kroz ekran,** iako je model to podržava (tabela `dodela` čuva sve dodele, a važi poslednja).
- **Dnevni limit kurira** računa samo pošiljke dodeljene tog dana; pošiljka dodeljena ranije, a koju kurir i dalje nosi, ne ulazi u današnje opterećenje.
- **Pošiljka ima najviše tri paketa** (tri reda u formi), a ukupna težina najviše 30 kg.
- **Novi korisnici se ne registruju kroz aplikaciju;** nalozi se prave kroz početne podatke.
- Lista pošiljki se ne deli na stranice (nema paginacije), što je dovoljno za obim probnih podataka.

## Provere

Evidencija ručnih provera, uključujući granične i neuspešne slučajeve i greške pronađene tokom razvoja, nalazi se u [`docs/provere.md`](docs/provere.md).

## AI pomoć

Način korišćenja AI alata po delovima projekta opisan je u zasebnom dokumentu **AI statement**, predatom uz projekat.

## Izvori

- Materijali sa predavanja i vežbi iz predmeta Razvoj softvera 2026/2027 (Flask, Jinja2, SQLAlchemy i MariaDB, Git i GitHub)
- Zvanična dokumentacija: Flask, Jinja, Flask-SQLAlchemy, Flask-WTF, Werkzeug
