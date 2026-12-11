import os
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_wtf import CSRFProtect
from sqlalchemy import URL
from werkzeug.security import generate_password_hash, check_password_hash
from models import (db, StatusPosiljke, Zona, TipDostave, Dispecer, Kurir, Mesto,
                    Klijent, Primalac, Posiljka, Paket, IstorijaStatusa, Dodela,
                    Cenovnik, Racun, Otkupnina)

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


@app.route("/moje-posiljke")
def moje_posiljke():
    if session.get("uloga") != "klijent":
        flash("Ova stranica je dostupna samo prijavljenim klijentima.")
        return redirect(url_for("prijava"), code=303)

    upit = (db.select(Posiljka)
            .where(Posiljka.sifra_klijenta == session["sifra"])
            .order_by(Posiljka.datum_kreiranja.desc()))

    posiljke = db.session.scalars(upit).all()

    return render_template("moje_posiljke.html", posiljke=posiljke)
