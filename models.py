from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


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

    @property
    def trenutni_status(self):
        poslednji = max(self.istorija, key=lambda z: z.sifra_zapisa)
        return poslednji.status

    @property
    def ukupna_tezina(self):
        return sum(p.tezina_kg for p in self.paketi)

    @property
    def poslednja_dodela(self):
        if not self.dodele:
            return None

        return max(self.dodele, key=lambda d: d.sifra_dodele)

    @property
    def broj_neuspesnih_dostava(self):
        return sum(1 for z in self.istorija
                   if z.status.naziv_statusa == "Neuspešna dostava")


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

    posiljka = db.relationship("Posiljka", backref=db.backref(
        "paketi", cascade="all, delete-orphan"))


class IstorijaStatusa(db.Model):
    __tablename__ = "istorija_statusa"
    sifra_zapisa = db.Column(db.Integer, primary_key=True)
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), nullable=False)
    sifra_statusa = db.Column(db.Integer, db.ForeignKey(
        "status_posiljke.sifra_statusa"), nullable=False)
    datum_vreme = db.Column(db.DateTime, nullable=False, default=datetime.now)
    napomena = db.Column(db.Text, nullable=True)

    posiljka = db.relationship("Posiljka", backref=db.backref(
        "istorija", cascade="all, delete-orphan"))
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
        "Posiljka", backref=db.backref("racun", uselist=False, cascade="all, delete-orphan"))
    cenovnik = db.relationship("Cenovnik")


class Otkupnina(db.Model):
    __tablename__ = "otkupnina"
    sifra_posiljke = db.Column(db.Integer, db.ForeignKey(
        "posiljka.sifra_posiljke"), primary_key=True, autoincrement=False)
    iznos = db.Column(db.Numeric(8, 2), nullable=False)
    datum_naplate = db.Column(db.DateTime, nullable=True)
    datum_isplate = db.Column(db.DateTime, nullable=True)

    posiljka = db.relationship(
        "Posiljka", backref=db.backref("otkupnina", uselist=False, cascade="all, delete-orphan"))
