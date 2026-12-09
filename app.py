import os
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import URL
from werkzeug.security import generate_password_hash, check_password_hash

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

db = SQLAlchemy(app)
csrf = CSRFProtect(app)


class StatusPosiljke(db.Model):
    __tablename__ = "status_posiljke"
    sifra_statusa = db.Column(db.Integer, primary_key=True)
    naziv_statusa = db.Column(db.String(50), nullable=False, unique=True)


class Zona(db.Model):
    __tablename__ = "zona"
    sifra_zone = db.Column(db.Integer, primary_key=True)
    naziv_zone = db.Column(db.String(50), nullable=False, unique=True)
    doplata = db.Column(db.Numeric(8, 2), nullable=False, default=0)


class TipDostave(db.Model):
    __tablename__ = "tip_dostave"
    sifra_tipa_dostave = db.Column(db.Integer, primary_key=True)
    naziv_tipa = db.Column(db.String(50), nullable=False, unique=True)


class Dispecer(db.Model):
    __tablename__ = "dispecer"
    sifra_dispecera = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    telefon = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    korisnicko_ime = db.Column(db.String(50), nullable=False, unique=True)
    lozinka = db.Column(db.String(255), nullable=False)


class Kurir(db.Model):
    __tablename__ = "kurir"
    sifra_kurira = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    telefon = db.Column(db.String(20), nullable=False)
    vozilo = db.Column(db.String(50), nullable=False)
    dnevni_limit_kg = db.Column(db.Numeric(8, 2), nullable=False)
    korisnicko_ime = db.Column(db.String(50), nullable=False, unique=True)
    lozinka = db.Column(db.String(255), nullable=False)


class Mesto(db.Model):
    __tablename__ = "mesto"
    sifra_mesta = db.Column(db.Integer, primary_key=True)
    naziv_mesta = db.Column(db.String(100), nullable=False)
    postanski_broj = db.Column(db.String(10), nullable=False, unique=True)
    sifra_zone = db.Column(db.Integer, db.ForeignKey(
        "zona.sifra_zone"), nullable=False)

    zona = db.relationship("Zona")


class Klijent(db.Model):
    __tablename__ = "klijent"
    sifra_klijenta = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    adresa = db.Column(db.String(100), nullable=False)
    sifra_mesta = db.Column(db.Integer, db.ForeignKey(
        "mesto.sifra_mesta"), nullable=False)
    telefon = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    korisnicko_ime = db.Column(db.String(50), nullable=False, unique=True)
    lozinka = db.Column(db.String(255), nullable=False)

    mesto = db.relationship("Mesto")


class Primalac(db.Model):
    __tablename__ = "primalac"
    sifra_primaoca = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    adresa = db.Column(db.String(100), nullable=False)
    sifra_mesta = db.Column(db.Integer, db.ForeignKey(
        "mesto.sifra_mesta"), nullable=False)
    telefon = db.Column(db.String(20), nullable=False)

    mesto = db.relationship("Mesto")


class Posiljka(db.Model):
    __tablename__ = "posiljka"
    sifra_posiljke = db.Column(db.Integer, primary_key=True)
    sifra_klijenta = db.Column(db.Integer, db.ForeignKey(
        "klijent.sifra_klijenta"), nullable=False)
    sifra_primaoca = db.Column(db.Integer, db.ForeignKey(
        "primalac.sifra_primaoca"), nullable=False)
    sifra_tipa_dostave = db.Column(db.Integer, db.ForeignKey(
        "tip_dostave.sifra_tipa_dostave"), nullable=False)
    sifra_dispecera = db.Column(db.Integer, db.ForeignKey(
        "dispecer.sifra_dispecera"), nullable=True)
    datum_kreiranja = db.Column(
        db.DateTime, nullable=False, default=datetime.now)
    datum_odobrenja = db.Column(db.DateTime, nullable=True)

    klijent = db.relationship("Klijent")
    primalac = db.relationship("Primalac")
    tip_dostave = db.relationship("TipDostave")
    dispecer = db.relationship("Dispecer")


class Paket(db.Model):
    __tablename__ = "paket"
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), primary_key=True)
    sifra_paketa = db.Column(db.Integer, primary_key=True, autoincrement=False)
    tezina_kg = db.Column(db.Numeric(8, 2), nullable=False)
    duzina_cm = db.Column(db.Numeric(6, 2), nullable=False)
    sirina_cm = db.Column(db.Numeric(6, 2), nullable=False)
    visina_cm = db.Column(db.Numeric(6, 2), nullable=False)
    opis_sadrzaja = db.Column(db.Text, nullable=True)

    posiljka = db.relationship("Posiljka", backref="paketi")


class IstorijaStatusa(db.Model):
    __tablename__ = "istorija_statusa"
    sifra_zapisa = db.Column(db.Integer, primary_key=True)
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), nullable=False)
    sifra_statusa = db.Column(db.Integer, db.ForeignKey(
        "status_posiljke.sifra_statusa"), nullable=False)
    datum_vreme = db.Column(db.DateTime, nullable=False, default=datetime.now)
    napomena = db.Column(db.Text, nullable=True)

    posiljka = db.relationship("Posiljka", backref="istorija")
    status = db.relationship("StatusPosiljke")


class Dodela(db.Model):
    __tablename__ = "dodela"
    sifra_dodele = db.Column(db.Integer, primary_key=True)
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), nullable=False)
    sifra_kurira = db.Column(db.Integer, db.ForeignKey(
        "kurir.sifra_kurira"), nullable=False)
    datum_dodele = db.Column(db.DateTime, nullable=False, default=datetime.now)

    posiljka = db.relationship("Posiljka", backref="dodele")
    kurir = db.relationship("Kurir")


class Cenovnik(db.Model):
    __tablename__ = "cenovnik"
    sifra_cenovnika = db.Column(db.Integer, primary_key=True)
    sifra_tipa_dostave = db.Column(db.Integer, db.ForeignKey(
        "tip_dostave.sifra_tipa_dostave"), nullable=False)
    tezina_od = db.Column(db.Numeric(8, 2), nullable=False)
    tezina_do = db.Column(db.Numeric(8, 2), nullable=False)
    cena = db.Column(db.Numeric(8, 2), nullable=False)

    tip_dostave = db.relationship("TipDostave")


class Racun(db.Model):
    __tablename__ = "racun"
    sifra_racuna = db.Column(db.Integer, primary_key=True)
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), nullable=False, unique=True)
    sifra_cenovnika = db.Column(db.Integer, db.ForeignKey(
        "cenovnik.sifra_cenovnika"), nullable=False)
    datum_izdavanja = db.Column(
        db.DateTime, nullable=False, default=datetime.now)
    iznos = db.Column(db.Numeric(8, 2), nullable=False)
    datum_uplate = db.Column(db.DateTime, nullable=True)

    posiljka = db.relationship(
        "Posiljka", backref=db.backref("racun", uselist=False))
    cenovnik = db.relationship("Cenovnik")


class Otkupnina(db.Model):
    __tablename__ = "otkupnina"
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), primary_key=True, autoincrement=False)
    iznos = db.Column(db.Numeric(8, 2), nullable=False)
    datum_naplate = db.Column(db.DateTime, nullable=True)
    datum_isplate = db.Column(db.DateTime, nullable=True)

    posiljka = db.relationship(
        "Posiljka", backref=db.backref("otkupnina", uselist=False))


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

    db.session.add_all([dispecer, kurir, klijent])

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

        flash("Pogrešno korisničko ime ili lozinka.")
    return render_template("prijava.html")


@app.route("/odjava", methods=["POST"])
def odjava():
    session.clear()
    flash("Odjavljeni ste.")
    return redirect(url_for("pocetna"), code=303)
