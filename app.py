import os
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_wtf import CSRFProtect
from sqlalchemy import URL
from werkzeug.security import generate_password_hash, check_password_hash
from models import (db, StatusPosiljke, Zona, TipDostave, Dispecer, Kurir, Mesto,
                    Klijent, Primalac, Posiljka, Paket, IstorijaStatusa, Dodela,
                    Cenovnik, Racun, Otkupnina)
from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import SQLAlchemyError
from flask import abort
from flask_wtf.csrf import CSRFError

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    "mysql+pymysql",
    username="kurirska",
    password=os.environ["DB_PASSWORD"],
    host="127.0.0.1",
    port=3306,
    database="kurirska_sluzba",
    query={"charset": "utf8mb4"},

)

db.init_app(app)
csrf = CSRFProtect(app)

DOZVOLJENI_PRELAZI = {
    "Dodeljena kuriru": ["Preuzeta"],
    "Preuzeta": ["U dostavi"],
    "U dostavi": ["Isporučena", "Neuspešna dostava"],
    "Neuspešna dostava": ["U dostavi"],
}

MAX_POKUSAJA_DOSTAVE = 3

OTKAZIVI_STATUSI = ["Kreirana", "Odobrena", "Dodeljena kuriru"]


def u_broj(tekst):
    tekst = tekst.strip().replace(",", ".")
    if not tekst:
        return None
    try:
        broj = Decimal(tekst)
    except InvalidOperation:
        raise ValueError(tekst)
    if not broj.is_finite():
        raise ValueError(tekst)
    return broj


def pronadji_cenu(sifra_tipa_dostave, ukupno_kg):
    upit = db.select(Cenovnik).where(
        Cenovnik.sifra_tipa_dostave == sifra_tipa_dostave,
        Cenovnik.tezina_od < ukupno_kg,
        Cenovnik.tezina_do >= ukupno_kg
    )
    return db.session.scalars(upit).first()


@app.errorhandler(CSRFError)
def csrf_greska(e):
    flash("Stranica je zastarela. Osvežite stranicu i pokušajte ponovo.", "greska")

    return redirect(url_for("pocetna"), code=303)


def status_po_nazivu(naziv):
    upit = db.select(StatusPosiljke).where(
        StatusPosiljke.naziv_statusa == naziv)
    return db.session.scalars(upit).first()


def opterecenje_kurira(sifra_kurira):
    pocetak_dana = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    upit = db.select(Dodela).where(
        Dodela.sifra_kurira == sifra_kurira,
        Dodela.datum_dodele >= pocetak_dana,
    )
    dodele = db.session.scalars(upit).all()
    return sum(d.posiljka.ukupna_tezina
               for d in dodele
               if d.posiljka.poslednja_dodela is d
               and d.posiljka.trenutni_status.naziv_statusa != "Otkazana")


@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Tabele napravljene")


@app.cli.command("reset-db")
def reset_db():
    db.drop_all()
    db.create_all()
    print("Baza je resetovana")


@app.cli.command("primer-podaci")
def primer_podaci():
    if db.session.scalars(db.select(StatusPosiljke)).first():
        print("Podaci već postoje. Porkeni reset-db ako želiš ispočetka")
        return

    for naziv in ["Kreirana", "Odobrena", "Dodeljena kuriru", "Preuzeta",
                  "U dostavi", "Isporučena", "Neuspešna dostava",
                  "Vraćena pošiljaocu", "Otkazana"]:
        db.session.add(StatusPosiljke(naziv_statusa=naziv))

    beograd = Zona(naziv_zone="Beograd", doplata=0)
    vojvodina = Zona(naziv_zone="Vojvodina", doplata=150)
    juzna_srbija = Zona(naziv_zone="Južna Srbija", doplata=250)
    db.session.add_all([beograd, vojvodina, juzna_srbija])

    bg = Mesto(naziv_mesta="Beograd", postanski_broj="11000", zona=beograd)
    ns = Mesto(naziv_mesta="Novi Sad", postanski_broj="21000", zona=vojvodina)
    np = Mesto(naziv_mesta="Novi Pazar",
               postanski_broj="36300", zona=juzna_srbija)
    db.session.add_all([bg, ns, np])

    standard = TipDostave(naziv_tipa="Standard")
    ekspres = TipDostave(naziv_tipa="Ekspres")
    db.session.add_all([standard, ekspres])

    db.session.add_all([
        Cenovnik(tip_dostave=standard, tezina_od=0, tezina_do=2, cena=350),
        Cenovnik(tip_dostave=standard, tezina_od=2, tezina_do=5, cena=450),
        Cenovnik(tip_dostave=standard, tezina_od=5, tezina_do=30, cena=700),
        Cenovnik(tip_dostave=ekspres, tezina_od=0, tezina_do=2, cena=550),
        Cenovnik(tip_dostave=ekspres, tezina_od=2, tezina_do=5, cena=700),
        Cenovnik(tip_dostave=ekspres, tezina_od=5, tezina_do=30, cena=1000),
    ])

    dispecer = Dispecer(ime="Marko", prezime="Petrović", telefon="064123456",
                        email="marko@dispec.com", korisnicko_ime="dispecer",
                        lozinka=generate_password_hash("dispecer123"))

    kurir = Kurir(ime="Jovan", prezime="Marković", telefon="061122456",
                  vozilo="Fiat Doblo", dnevni_limit_kg=100, korisnicko_ime="kurir",
                  lozinka=generate_password_hash("kurir123"))

    klijent = Klijent(ime="Aleksandar", prezime="Tošić",
                      adresa="Školska 15", mesto=bg, telefon="062444556", email="aleksandar@gmail.com",
                      korisnicko_ime="klijent", lozinka=generate_password_hash("aleksandar11"))

    klijent2 = Klijent(ime="Marija", prezime="Jovanović", adresa="Bulevar oslobođenja 20",
                       mesto=ns, telefon="0631234567", email="marija@gmail.com",
                       korisnicko_ime="marija", lozinka=generate_password_hash("marija123"))

    kurir2 = Kurir(ime="Petar", prezime="Nikolić", telefon="0659876543",
                   vozilo="Skuter", dnevni_limit_kg=50, korisnicko_ime="petar",
                   lozinka=generate_password_hash("petar123"))

    db.session.add_all([dispecer, kurir, klijent, klijent2, kurir2])

    db.session.commit()
    print("Primer podaci upisani.")


@app.route("/")
def pocetna():
    return render_template("pocetna.html")


@app.route("/prijava", methods=["GET", "POST"])
def prijava():
    if request.method == "POST":
        korisnicko_ime = request.form.get("korisnicko_ime", "").strip()
        lozinka = request.form.get("lozinka", "")

        for model, uloga, kolona_sifre in [
            (Klijent, "klijent", "sifra_klijenta"),
            (Dispecer, "dispecer", "sifra_dispecera"),
            (Kurir, "kurir", "sifra_kurira"),
        ]:
            korisnik = db.session.scalars(
                db.select(model).where(model.korisnicko_ime == korisnicko_ime)
            ).first()
            if korisnik and check_password_hash(korisnik.lozinka, lozinka):
                session.clear()
                session["uloga"] = uloga
                session["sifra"] = getattr(korisnik, kolona_sifre)
                session["ime"] = korisnik.ime
                flash(f"Dobro došli, {korisnik.ime}!")
                return redirect(url_for("pocetna"), code=303)

        flash("Pogrešno korisničko ime ili lozinka.", "greska")
    return render_template("prijava.html")


@app.route("/odjava", methods=["POST"])
def odjava():
    session.clear()
    flash("Odjavljeni ste.")
    return redirect(url_for("pocetna"), code=303)


@app.route("/zaboravljena-lozinka", methods=["GET", "POST"])
def zaboravljena_lozinka():
    greske = []
    if request.method == "POST":
        korisnicko_ime = request.form.get("korisnicko_ime", "").strip()
        kontakt = request.form.get("kontakt", "").strip()
        poruka = request.form.get("poruka", "").strip()

        if not korisnicko_ime:
            greske.append("Korisničko ime je obavezno polje.")
        if not kontakt:
            greske.append("Kontakt (email ili telefon) je obavezno polje.")
        if len(poruka) > 500:
            greske.append("Poruka može imati najviše 500 znakova.")

        if not greske:
            flash(
                "Zahtev je prosleđen podršci. Kontaktiraćemo vas radi postavljanja nove lozinke.")
            # SIMULACIJA: zahtev se nigde ne čuva i ne šalje; odgovor je isti za svako korisničko ime
            return redirect(url_for("prijava"), code=303)

    return render_template("zaboravljena_lozinka.html",
                           greske=greske, forma=request.form)


@app.route("/moje-posiljke")
def moje_posiljke():
    if session.get("uloga") != "klijent":
        flash("Ova stranica je dostupna samo prijavljenim klijentima.", "greska")
        return redirect(url_for("prijava"), code=303)

    upit = (db.select(Posiljka)
            .where(Posiljka.sifra_klijenta == session["sifra"])
            .order_by(Posiljka.datum_kreiranja.desc()))

    posiljke = db.session.scalars(upit).all()

    return render_template("moje_posiljke.html", posiljke=posiljke)


@app.route("/nova-posiljka", methods=["GET", "POST"])
def nova_posiljka():
    if session.get("uloga") != "klijent":
        flash("Ova stranica je dostupna samo prijavljenim klijentima.", "greska")
        return redirect(url_for("prijava"), code=303)

    mesta = db.session.scalars(
        db.select(Mesto).order_by(Mesto.naziv_mesta)).all()
    tipovi = db.session.scalars(db.select(TipDostave)).all()

    greske = []

    if request.method == "POST":
        ime = request.form.get("ime", "").strip()
        prezime = request.form.get("prezime", "").strip()
        adresa = request.form.get("adresa", "").strip()
        telefon = request.form.get("telefon", "").strip()

        for naziv, vrednost in [("Ime", ime), ("Prezime", prezime), ("Adresa", adresa), ("Telefon", telefon)]:

            if not vrednost:
                greske.append(f"{naziv} primaoca je obavezno polje.")

        try:
            mesto = db.session.get(Mesto, int(
                request.form.get("sifra_mesta", "")))
        except ValueError:
            mesto = None
        try:
            tip = db.session.get(TipDostave, int(
                request.form.get("sifra_tipa_dostave", "")))
        except ValueError:
            tip = None
        if mesto is None:
            greske.append("Izabrano mesto ne postoji.")
        if tip is None:
            greske.append("Izabrani tip dostave ne postoji.")

        paketi = []
        popunjenih_redova = 0

        for i in [1, 2, 3]:
            polja = [request.form.get(f"{naziv}_{i}", "")
                     for naziv in ("tezina", "duzina", "sirina", "visina")]
            opis = request.form.get(f"opis_{i}", "").strip()
            if not any(p.strip() for p in polja) and not opis:
                continue
            popunjenih_redova += 1
            try:
                tezina, duzina, sirina, visina = [u_broj(p) for p in polja]
            except ValueError:
                greske.append(
                    f"Paket {i}: težina i dimenzije moraju biti brojevi.")
                continue
            if None in (tezina, duzina, sirina, visina):
                greske.append(
                    f"Paket {i}: unesite težinu i sve tri dimenzije.")
            elif min(tezina, duzina, sirina, visina) <= 0:
                greske.append(
                    f"Paket {i}: težina i dimenzije moraju biti veće od nule.")
            elif max(duzina, sirina, visina) > 300:
                greske.append(
                    f"Paket {i}: nijedna dimenzija ne sme biti veća od 300 cm.")
            else:
                paketi.append({"tezina_kg": tezina, "duzina_cm": duzina, "sirina_cm": sirina, "visina_cm": visina,
                               "opis_sadrzaja": opis or None})

        if popunjenih_redova == 0:
            greske.append("Pošiljka mora imati bar jedan paket.")

        try:
            otkupnina = u_broj(request.form.get("otkupnina", ""))
        except ValueError:
            otkupnina = None
            greske.append("Otkupnina mora biti broj.")
        if otkupnina is not None and not 0 < otkupnina <= 500000:
            greske.append(
                "Otkupnina mora biti veća od 0 i najviše 500.000 din.")

        cenovnik = None
        if not greske:
            ukupno_kg = sum(p["tezina_kg"] for p in paketi)
            cenovnik = pronadji_cenu(tip.sifra_tipa_dostave, ukupno_kg)
            if cenovnik is None:
                greske.append(f"Ukupna težina {ukupno_kg} kg nije u cenovniku "
                              "(najviše 30 kg po pošiljci).")

        if not greske:
            kreirana = db.session.scalars(
                db.select(StatusPosiljke).where(
                    StatusPosiljke.naziv_statusa == "Kreirana")
            ).first()
            primalac = Primalac(ime=ime, prezime=prezime, adresa=adresa,
                                telefon=telefon, mesto=mesto)
            posiljka = Posiljka(sifra_klijenta=session["sifra"],
                                primalac=primalac, tip_dostave=tip)
            db.session.add(posiljka)
            for rb, podaci in enumerate(paketi, start=1):
                db.session.add(
                    Paket(posiljka=posiljka, sifra_paketa=rb, **podaci))
            db.session.add(IstorijaStatusa(posiljka=posiljka, status=kreirana))
            db.session.add(Racun(posiljka=posiljka, cenovnik=cenovnik,
                                 iznos=cenovnik.cena + mesto.zona.doplata))

            if otkupnina is not None:
                db.session.add(Otkupnina(posiljka=posiljka, iznos=otkupnina))
            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                greske.append(
                    "Pošiljka nije sačuvana zbog greške u bazi. Pokušajte ponovo.")
            else:
                flash(f"Pošiljka br. {posiljka.sifra_posiljke} je kreirana. "
                      f"Cena: {posiljka.racun.iznos} din.")
                return redirect(url_for("moje_posiljke"), code=303)

    return render_template("nova_posiljka.html", mesta=mesta, tipovi=tipovi, greske=greske, forma=request.form)


@app.route("/posiljka/<int:sifra_posiljke>")
def detalji_posiljke(sifra_posiljke):
    if session.get("uloga") != "klijent":
        flash("Ova stranica je dostupna samo prijavljenim klijentima.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)
    if posiljka.sifra_klijenta != session["sifra"]:
        abort(404)

    return render_template("detalji_posiljke.html", posiljka=posiljka)


@app.route("/posiljka/<int:sifra_posiljke>/obrisi", methods=["GET", "POST"])
def obrisi_posiljku(sifra_posiljke):
    if session.get("uloga") != "klijent":
        flash("Ova stranica je dostupna samo prijavljenim klijentima.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)
    if posiljka.sifra_klijenta != session["sifra"]:
        abort(404)

    if posiljka.trenutni_status.naziv_statusa != "Kreirana":
        flash("Pošiljka se može obrisati samo dok je u statusu Kreirana.", "greska")
        return redirect(url_for("detalji_posiljke", sifra_posiljke=sifra_posiljke), code=303)

    if request.method == "POST":
        primalac = posiljka.primalac
        db.session.delete(posiljka)
        db.session.delete(primalac)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            flash("Pošiljka nije obrisana zbog greške u bazi.", "greska")
            return redirect(url_for("detalji_posiljke", sifra_posiljke=sifra_posiljke), code=303)
        flash(f"Pošiljka br. {sifra_posiljke} je obrisana.")
        return redirect(url_for("moje_posiljke"), code=303)

    return render_template("obrisi_posiljku.html", posiljka=posiljka)


@app.route("/dispecer/posiljke")
def dispecer_posiljke():
    if session.get("uloga") != "dispecer":
        flash("Ova stranica je dostupna samo dispečerima.", "greska")
        return redirect(url_for("prijava"), code=303)

    sifra_statusa = request.args.get("status", type=int)
    statusi = db.session.scalars(
        db.select(StatusPosiljke).order_by(StatusPosiljke.sifra_statusa)
    ).all()
    posiljke = db.session.scalars(
        db.select(Posiljka).order_by(Posiljka.datum_kreiranja.desc())
    ).all()

    if sifra_statusa is not None:
        posiljke = [p for p in posiljke
                    if p.trenutni_status.sifra_statusa == sifra_statusa]

    kuriri = [(k, opterecenje_kurira(k.sifra_kurira))
              for k in db.session.scalars(db.select(Kurir)).all()]

    return render_template("dispecer_posiljke.html", posiljke=posiljke, statusi=statusi, izabrani_status=sifra_statusa, kuriri=kuriri, otkazivi=OTKAZIVI_STATUSI)


@app.route("/dispecer/posiljka/<int:sifra_posiljke>/odobri", methods=["POST"])
def odobri_posiljku(sifra_posiljke):
    if session.get("uloga") != "dispecer":
        flash("Ova stranica je dostupna samo dispečerima.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)

    if posiljka.trenutni_status.naziv_statusa != "Kreirana":
        flash(
            f"Pošiljka br. {sifra_posiljke} nije u statusu Kreirana i ne može se odobriti.", "greska")
        return redirect(url_for("dispecer_posiljke"), code=303)

    posiljka.sifra_dispecera = session["sifra"]
    posiljka.datum_odobrenja = datetime.now()
    db.session.add(IstorijaStatusa(posiljka=posiljka,
                   status=status_po_nazivu("Odobrena")))

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Pošiljka nije odobrena zbog greške u bazi.", "greska")
        return redirect(url_for("dispecer_posiljke"), code=303)

    flash(f"Pošiljka br. {sifra_posiljke} je odobrena.")
    return redirect(url_for("dispecer_posiljke"), code=303)


@app.route("/dispecer/posiljka/<int:sifra_posiljke>/dodeli", methods=["POST"])
def dodeli_kuriru(sifra_posiljke):
    if session.get("uloga") != "dispecer":
        flash("Ova stranica je dostupna samo dispečerima.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)

    if posiljka.trenutni_status.naziv_statusa != "Odobrena":
        flash(
            f"Pošiljka br. {sifra_posiljke} nije u statusu Odobrena i ne može se dodeliti.", "greska")
        return redirect(url_for("dispecer_posiljke"), code=303)

    try:
        kurir = db.session.get(Kurir, int(
            request.form.get("sifra_kurira", "")))
    except ValueError:
        kurir = None
    if kurir is None:
        flash("Izabrani kurir ne postoji.", "greska")
        return redirect(url_for("dispecer_posiljke"), code=303)

    vec_ima = opterecenje_kurira(kurir.sifra_kurira)
    if vec_ima + posiljka.ukupna_tezina > kurir.dnevni_limit_kg:
        flash(f"Kurir {kurir.ime} {kurir.prezime} ne može da preuzme pošiljku od "
              f"{posiljka.ukupna_tezina} kg: danas već ima {vec_ima} kg, "
              f"a limit je {kurir.dnevni_limit_kg} kg.", "greska")
        return redirect(url_for("dispecer_posiljke"), code=303)

    db.session.add(Dodela(posiljka=posiljka, kurir=kurir))
    db.session.add(IstorijaStatusa(posiljka=posiljka,
                                   status=status_po_nazivu("Dodeljena kuriru")))

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Pošiljka nije dodeljena zbog greške u bazi.", "greska")
        return redirect(url_for("dispecer_posiljke"), code=303)

    flash(
        f"Pošiljka br. {sifra_posiljke} je dodeljena kuriru {kurir.ime} {kurir.prezime}.")
    return redirect(url_for("dispecer_posiljke"), code=303)


@app.route("/dispecer/posiljka/<int:sifra_posiljke>/otkazi", methods=["POST"])
def otkazi_posiljku(sifra_posiljke):
    if session.get("uloga") != "dispecer":
        flash("Ova stranica je dostupna samo dispečerima.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)
    trenutni = posiljka.trenutni_status.naziv_statusa
    razlog = request.form.get("razlog", "").strip()

    if trenutni not in OTKAZIVI_STATUSI:
        flash(
            f"Pošiljka br. {sifra_posiljke} je u statusu „{trenutni}” i ne može se otkazati.", "greska")
    elif not razlog:
        flash("Za otkazivanje morate upisati razlog", "greska")
    else:
        db.session.add(IstorijaStatusa(posiljka=posiljka,
                       status=status_po_nazivu("Otkazana"), napomena=razlog))

    try:
        db.session.commit()
        flash(f"Pošiljka br. {sifra_posiljke} je otkazana.")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Pošiljka nije otkazana zbog greške u bazi.", "greska")

    return redirect(url_for("dispecer_posiljke"), code=303)


@app.route("/dispecer/otkupnine")
def dispecer_otkupnine():
    if session.get("uloga") != "dispecer":
        flash("Ova stranica je dostupna samo dispečerima.", "greska")
        return redirect(url_for("prijava"), code=303)

    upit = (db.select(Otkupnina)
            .where(Otkupnina.datum_naplate.is_not(None))
            .order_by(Otkupnina.datum_naplate.desc()))

    otkupnine = db.session.scalars(upit).all()
    return render_template("dispecer_otkupnine.html", otkupnine=otkupnine)


@app.route("/dispecer/otkupnina/<int:sifra_posiljke>/isplati", methods=["POST"])
def isplati_otkupninu(sifra_posiljke):
    if session.get("uloga") != "dispecer":
        flash("Ova stranica je dostupna samo dispečerima.", "greska")
        return redirect(url_for("prijava"), code=303)

    otkupnina = db.get_or_404(Otkupnina, sifra_posiljke)

    if otkupnina.datum_naplate is None:
        flash(
            f"Otkupnina za pošiljku br. {sifra_posiljke} još nije naplaćena od primaoca.", "greska")
    elif otkupnina.datum_isplate is not None:
        flash(
            f"Otkupnina za pošiljku br. {sifra_posiljke} je već isplaćena.", "greska")
    else:
        otkupnina.datum_isplate = datetime.now()
        try:
            db.session.commit()
            flash(f"Otkupnina od {otkupnina.iznos} din isplaćena klijentu "
                  f"{otkupnina.posiljka.klijent.ime} {otkupnina.posiljka.klijent.prezime}.")
        except SQLAlchemyError:
            db.session.rollback()
            flash("Isplata nije sačuvana zbog greške u bazi.", "greska")

    return redirect(url_for("dispecer_otkupnine"), code=303)


@app.route("/kurir/posiljke")
def kurir_posiljke():
    if session.get("uloga") != "kurir":
        flash("Ova stranica je dostupna samo kuririma.", "greska")
        return redirect(url_for("prijava"), code=303)

    dodele = db.session.scalars(
        db.select(Dodela).where(Dodela.sifra_kurira == session["sifra"])
    ).all()
    posiljke = [d.posiljka for d in dodele
                if d.posiljka.poslednja_dodela is d
                and d.posiljka.trenutni_status.naziv_statusa in DOZVOLJENI_PRELAZI]

    return render_template("kurir_posiljke.html", posiljke=posiljke, prelazi=DOZVOLJENI_PRELAZI)


@app.route("/kurir/posiljka/<int:sifra_posiljke>/status", methods=["POST"])
def promeni_status(sifra_posiljke):
    if session.get("uloga") != "kurir":                          # samo kurir
        flash("Ova stranica je dostupna samo kuririma.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)
    dodela = posiljka.poslednja_dodela
    if dodela is None or dodela.sifra_kurira != session["sifra"]:
        abort(404)

    trenutni = posiljka.trenutni_status.naziv_statusa
    novi = request.form.get("novi_status", "")
    napomena = request.form.get("napomena", "").strip() or None

    if novi not in DOZVOLJENI_PRELAZI.get(trenutni, []):
        flash(
            f"Prelaz iz statusa „{trenutni}” u „{novi}” nije dozvoljen.", "greska")
        return redirect(url_for("kurir_posiljke"), code=303)

    if novi == "Neuspešna dostava" and not napomena:
        flash("Za neuspešnu dostavu morate upisati razlog u napomenu.", "greska")
        return redirect(url_for("kurir_posiljke"), code=303)

    db.session.add(IstorijaStatusa(posiljka=posiljka,
                   status=status_po_nazivu(novi), napomena=napomena))

    vracena = False
    if novi == "Neuspešna dostava":
        neuspesnih = posiljka.broj_neuspesnih_dostava
        if neuspesnih >= MAX_POKUSAJA_DOSTAVE:
            db.session.add(IstorijaStatusa(posiljka=posiljka, status=status_po_nazivu("Vraćena pošiljaocu"),
                                           napomena=f"Automatski posle {neuspesnih} neuspešna pokušaja dostave."))
            vracena = True

    if novi == "Isporučena" and posiljka.otkupnina:
        posiljka.otkupnina.datum_naplate = datetime.now()

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Status nije promenjen zbog greške u bazi.", "greska")
        return redirect(url_for("kurir_posiljke"), code=303)

    if vracena:
        flash(f"Pošiljka br. {sifra_posiljke}: {MAX_POKUSAJA_DOSTAVE}. neuspešna dostava, "
              "pošiljka se vraća pošiljaocu.", "greska")
    else:
        flash(f"Pošiljka br. {sifra_posiljke}: status promenjen u „{novi}”.")
    return redirect(url_for("kurir_posiljke"), code=303)


@app.route("/posiljka/<int:sifra_posiljke>/plati", methods=["POST"])
def plati_racun(sifra_posiljke):
    if session.get("uloga") != "klijent":
        flash("Ova stranica je dostupna samo prijavljenim klijentima.", "greska")
        return redirect(url_for("prijava"), code=303)

    posiljka = db.get_or_404(Posiljka, sifra_posiljke)
    if posiljka.sifra_klijenta != session["sifra"]:
        abort(404)

    if posiljka.datum_odobrenja is None:
        flash("Račun možete platiti tek kada dispečer odobri pošiljku.", "greska")
    elif posiljka.racun.datum_uplate is not None:
        flash("Račun za ovu pošiljku je već plaćen.", "greska")
    else:
        posiljka.racun.datum_uplate = datetime.now()
        try:
            db.session.commit()
            flash(f"Račun od {posiljka.racun.iznos} din je plaćen.")
        except SQLAlchemyError:
            db.session.rollback()
            flash("Plaćanje nije sačuvano zbog greške u bazi.", "greska")

    return redirect(url_for("detalji_posiljke", sifra_posiljke=sifra_posiljke), code=303)
