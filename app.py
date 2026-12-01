from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import URL

app = Flask(__name__)
app.config["SECRET_KEY"] = "kurirska-sluzba-razvoj-kljuc-2026"
app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    "mysql+pymysql",
    username="kurirska",
    password="Nikola112534",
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


class Klijent(db.Model):
    __tablename__ = "klijent"
    sifra_klijenta = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    adresa = db.Column(db.String(100), nullable=False)
    telefon = db.Column(db.String(20), nullable=False)
    korisnicko_ime = db.Column(db.String(50), nullable=False, unique=True)
    lozinka = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    sifra_mesta = db.Column(db.Integer, db.ForeignKey(
        "mesto.sifra_mesta"), nullable=False)

    mesto = db.relationship("Mesto")


class Primalac(db.Model):
    __tablename__ = "primalac"
    sifra_primaoca = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    adresa = db.Column(db.String(100), nullable=False)
    telefon = db.Column(db.String(20), nullable=False)
    sifra_mesta = db.Column(db.Integer, db.ForeignKey(
        "mesto.sifra_mesta"), nullable=False)

    mesto = db.relationship("Mesto")


@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Tabele napravljene")


@app.route("/")
def pocetna():
    return "Kurirska sluzba radi"
