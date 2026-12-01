from flask import Flask

app = Flask(__name__)


@app.route("/")
def pocetna():
    return "Kurirska sluzba radi"
