from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/anime_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

class Kategorija(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    naziv = db.Column(db.String(50), nullable=False)
    animei = db.relationship('Anime', backref='kategorija', lazy=True)

class Anime(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    naslov = db.Column(db.String(100), nullable=False)
    broj_epizoda = db.Column(db.Integer, nullable=True)
    status = db.Column(db.String(50), nullable=True)
    kategorija_id = db.Column(db.Integer, db.ForeignKey('kategorija.id'), nullable=False)
    likovi = db.relationship('Lik', backref='anime', lazy=True)
    recenzije = db.relationship('Recenzija', backref='anime', lazy=True)

class Lik(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(100), nullable=False)
    opis_moci = db.Column(db.Text, nullable=True)
    anime_id = db.Column(db.Integer, db.ForeignKey('anime.id'), nullable=False)

class Recenzija(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ocjena = db.Column(db.Integer, nullable=False)
    komentar = db.Column(db.Text, nullable=True)
    anime_id = db.Column(db.Integer, db.ForeignKey('anime.id'), nullable=False)

@app.route('/', methods=['GET'])
def pocetna():
    return "Backend server radi! Dobrodosli u Anime API."

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_stats():
    broj_kategorija = Kategorija.query.count()
    broj_animea = Anime.query.count()
    broj_likova = Lik.query.count()
    broj_recenzija = Recenzija.query.count()
    return jsonify({
        'kategorije': broj_kategorija,
        'animei': broj_animea,
        'likovi': broj_likova,
        'recenzije': broj_recenzija
    })

@app.route('/api/kategorije', methods=['GET'])
def get_kategorije():
    kategorije = Kategorija.query.all()
    rezultat = [{'id': k.id, 'naziv': k.naziv} for k in kategorije]
    return jsonify(rezultat)

@app.route('/api/kategorije', methods=['POST'])
def add_kategorija():
    podaci = request.get_json()
    nova_kategorija = Kategorija(naziv=podaci['naziv'])
    db.session.add(nova_kategorija)
    db.session.commit()
    return jsonify({'poruka': 'Kategorija uspjesno dodana!'}), 201

@app.route('/api/kategorije/<int:id>', methods=['PUT'])
def update_kategorija(id):
    kategorija = Kategorija.query.get_or_404(id)
    podaci = request.get_json()
    kategorija.naziv = podaci['naziv']
    db.session.commit()
    return jsonify({'poruka': 'Kategorija uspjesno azurirana!'})

@app.route('/api/kategorije/<int:id>', methods=['DELETE'])
def delete_kategorija(id):
    kategorija = Kategorija.query.get_or_404(id)
    db.session.delete(kategorija)
    db.session.commit()
    return jsonify({'poruka': 'Kategorija uspjesno obrisana!'})

@app.route('/api/anime', methods=['GET'])
def get_anime():
    animei = Anime.query.all()
    rezultat = []
    for a in animei:
        rezultat.append({
            'id': a.id,
            'naslov': a.naslov,
            'broj_epizoda': a.broj_epizoda,
            'status': a.status,
            'kategorija_id': a.kategorija_id,
            'kategorija_naziv': a.kategorija.naziv if a.kategorija else 'Nepoznato'
        })
    return jsonify(rezultat)

@app.route('/api/anime', methods=['POST'])
def add_anime():
    podaci = request.get_json()
    novi_anime = Anime(
        naslov=podaci['naslov'],
        broj_epizoda=podaci.get('broj_epizoda'),
        status=podaci.get('status'),
        kategorija_id=podaci['kategorija_id']
    )
    db.session.add(novi_anime)
    db.session.commit()
    return jsonify({'poruka': 'Anime uspjesno dodan!'}), 201

@app.route('/api/anime/<int:id>', methods=['PUT'])
def update_anime(id):
    anime = Anime.query.get_or_404(id)
    podaci = request.get_json()
    anime.naslov = podaci['naslov']
    anime.broj_epizoda = podaci.get('broj_epizoda')
    anime.status = podaci.get('status')
    anime.kategorija_id = podaci['kategorija_id']
    db.session.commit()
    return jsonify({'poruka': 'Anime uspjesno azuriran!'})

@app.route('/api/anime/<int:id>', methods=['DELETE'])
def delete_anime(id):
    anime = Anime.query.get_or_404(id)
    db.session.delete(anime)
    db.session.commit()
    return jsonify({'poruka': 'Anime uspjesno obrisan!'})

@app.route('/api/likovi', methods=['GET'])
def get_likovi():
    likovi = Lik.query.all()
    rezultat = []
    for l in likovi:
        rezultat.append({
            'id': l.id,
            'ime': l.ime,
            'opis_moci': l.opis_moci,
            'anime_id': l.anime_id,
            'anime_naslov': l.anime.naslov if l.anime else 'Nepoznato'
        })
    return jsonify(rezultat)

@app.route('/api/likovi', methods=['POST'])
def add_lik():
    podaci = request.get_json()
    novi_lik = Lik(
        ime=podaci['ime'],
        opis_moci=podaci.get('opis_moci'),
        anime_id=podaci['anime_id']
    )
    db.session.add(novi_lik)
    db.session.commit()
    return jsonify({'poruka': 'Lik uspjesno dodan!'}), 201

@app.route('/api/likovi/<int:id>', methods=['PUT'])
def update_lik(id):
    lik = Lik.query.get_or_404(id)
    podaci = request.get_json()
    lik.ime = podaci['ime']
    lik.opis_moci = podaci.get('opis_moci')
    lik.anime_id = podaci['anime_id']
    db.session.commit()
    return jsonify({'poruka': 'Lik uspjesno azuriran!'})

@app.route('/api/likovi/<int:id>', methods=['DELETE'])
def delete_lik(id):
    lik = Lik.query.get_or_404(id)
    db.session.delete(lik)
    db.session.commit()
    return jsonify({'poruka': 'Lik uspjesno obrisan!'})

@app.route('/api/recenzije', methods=['GET'])
def get_recenzije():
    recenzije = Recenzija.query.all()
    rezultat = []
    for r in recenzije:
        rezultat.append({
            'id': r.id,
            'ocjena': r.ocjena,
            'komentar': r.komentar,
            'anime_id': r.anime_id,
            'anime_naslov': r.anime.naslov if r.anime else 'Nepoznato'
        })
    return jsonify(rezultat)

@app.route('/api/recenzije', methods=['POST'])
def add_recenzija():
    podaci = request.get_json()
    nova_recenzija = Recenzija(
        ocjena=podaci['ocjena'],
        komentar=podaci.get('komentar'),
        anime_id=podaci['anime_id']
    )
    db.session.add(nova_recenzija)
    db.session.commit()
    return jsonify({'poruka': 'Recenzija uspjesno dodana!'}), 201

@app.route('/api/recenzije/<int:id>', methods=['PUT'])
def update_recenzija(id):
    recenzija = Recenzija.query.get_or_404(id)
    podaci = request.get_json()
    recenzija.ocjena = podaci['ocjena']
    recenzija.komentar = podaci.get('komentar')
    recenzija.anime_id = podaci['anime_id']
    db.session.commit()
    return jsonify({'poruka': 'Recenzija uspjesno azurirana!'})

@app.route('/api/recenzije/<int:id>', methods=['DELETE'])
def delete_recenzija(id):
    recenzija = Recenzija.query.get_or_404(id)
    db.session.delete(recenzija)
    db.session.commit()
    return jsonify({'poruka': 'Recenzija uspjesno obrisana!'})

if __name__ == '__main__':
    app.run(debug=True)