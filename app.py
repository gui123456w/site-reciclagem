from flask import Flask, jsonify, request, g, send_from_directory
import mysql.connector
import os

app = Flask(__name__, static_folder='.', static_url_path='')
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'reciclagemDB'
}
AUTH_TOKEN = os.getenv('API_TOKEN', 'meu-token-seguro')


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = mysql.connector.connect(**DB_CONFIG)
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


def require_api_key():
    token = request.headers.get('X-API-KEY')
    if token != AUTH_TOKEN:
        return jsonify({'error': 'Token inválido ou ausente'}), 401
    return None


@app.route('/')
def inicio():
    return send_from_directory('.', 'index.html')


@app.route('/api/locais', methods=['GET'])
def listar_locais():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    tipo_material = request.args.get('tipo_material', '').strip()

    if tipo_material:
        query = '''
            SELECT l.* FROM locais l
            JOIN locais_materiais lm ON l.id_local = lm.id_local
            JOIN tiposMaterial tm ON lm.id_material = tm.id_material
            WHERE tm.nome LIKE %s
        '''
        cursor.execute(query, (f'%{tipo_material}%',))
    else:
        cursor.execute('SELECT * FROM locais')

    registros = cursor.fetchall()
    cursor.close()
    return jsonify(registros)


@app.route('/api/locais', methods=['POST'])
def adicionar_local():
    error = require_api_key()
    if error:
        return error

    data = request.get_json() or {}
    nome = data.get('nome')
    endereco = data.get('endereco')
    horario = data.get('horario')
    latitude = data.get('latitude')
    longitude = data.get('longitude')

    if not nome or not endereco:
        return jsonify({'error': 'Campos nome e endereco são obrigatórios'}), 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        'INSERT INTO locais (nome, endereco, horario, latitude, longitude) VALUES (%s, %s, %s, %s, %s)',
        (nome, endereco, horario, latitude, longitude),
    )
    db.commit()
    novo_id = cursor.lastrowid
    cursor.close()

    return jsonify({'id_local': novo_id, 'nome': nome, 'endereco': endereco, 'horario': horario, 'latitude': latitude, 'longitude': longitude}), 201


@app.route('/api/locais/<int:local_id>', methods=['PUT'])
def atualizar_local(local_id):
    error = require_api_key()
    if error:
        return error

    data = request.get_json() or {}
    nome = data.get('nome')
    endereco = data.get('endereco')
    horario = data.get('horario')
    latitude = data.get('latitude')
    longitude = data.get('longitude')

    if not nome or not endereco:
        return jsonify({'error': 'Campos nome e endereco são obrigatórios'}), 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        'UPDATE locais SET nome = %s, endereco = %s, horario = %s, latitude = %s, longitude = %s WHERE id_local = %s',
        (nome, endereco, horario, latitude, longitude, local_id),
    )
    db.commit()

    if cursor.rowcount == 0:
        cursor.close()
        return jsonify({'error': 'Local não encontrado'}), 404

    cursor.close()
    return jsonify({'id_local': local_id, 'nome': nome, 'endereco': endereco, 'horario': horario, 'latitude': latitude, 'longitude': longitude})


@app.route('/api/locais/<int:local_id>', methods=['DELETE'])
def remover_local(local_id):
    error = require_api_key()
    if error:
        return error

    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM locais WHERE id_local = %s', (local_id,))
    db.commit()

    if cursor.rowcount == 0:
        cursor.close()
        return jsonify({'error': 'Local não encontrado'}), 404

    cursor.close()
    return '', 204


@app.route('/api/tipos_material', methods=['GET'])
def listar_tipos_material():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute('SELECT * FROM tiposMaterial')
    registros = cursor.fetchall()
    cursor.close()
    return jsonify(registros)


if __name__ == '__main__':
    app.run(debug=True)
