import mysql.connector
import os

# Configurações do banco (ajuste conforme seu MySQL)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Altere se necessário
    'password': '',  # Altere se necessário
    'database': 'reciclagemDB'
}

def create_database():
    # Conectar sem especificar database para criar
    conn = mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS reciclagemDB")
    conn.commit()
    cursor.close()
    conn.close()

def setup_tables():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # Criar tabelas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(100) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE,
            idade INT CHECK (idade >= 0),
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS locais (
            id_local INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(100) NOT NULL,
            endereco VARCHAR(200) NOT NULL,
            horario VARCHAR(100),
            avaliacao_media DECIMAL(2,1) DEFAULT 0.0,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            latitude DECIMAL(10, 8),
            longitude DECIMAL(11, 8)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tiposMaterial (
            id_material INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(50) NOT NULL UNIQUE,
            instrucoes_preparo TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS locais_materiais (
            id_local INT,
            id_material INT,
            PRIMARY KEY (id_local, id_material),
            FOREIGN KEY (id_local) REFERENCES locais(id_local) ON DELETE CASCADE,
            FOREIGN KEY (id_material) REFERENCES tiposMaterial(id_material) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuario_pontos (
            id_usuario INT PRIMARY KEY,
            total_pontos INT DEFAULT 0,
            ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favoritos (
            id_usuario INT,
            id_local INT,
            PRIMARY KEY (id_usuario, id_local),
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
            FOREIGN KEY (id_local) REFERENCES locais(id_local) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS avaliacoes (
            id_avaliacao INT AUTO_INCREMENT PRIMARY KEY,
            id_usuario INT NOT NULL,
            id_local INT NOT NULL,
            nota INT NOT NULL CHECK (nota BETWEEN 1 AND 5),
            comentario TEXT,
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
            FOREIGN KEY (id_local) REFERENCES locais(id_local) ON DELETE CASCADE
        )
    ''')

    # Índices
    cursor.execute('CREATE INDEX IF NOT EXISTS id_usuarios_email ON usuarios(email)')
    cursor.execute('CREATE INDEX IF NOT EXISTS id_locais_nome ON locais(nome)')

    # Inserts
    cursor.execute("INSERT IGNORE INTO usuarios (nome, email, idade) VALUES (%s, %s, %s)", ('Ana Silva', 'ana@email.com', 20))
    cursor.execute("INSERT IGNORE INTO usuarios (nome, email, idade) VALUES (%s, %s, %s)", ('Carlos Souza', 'carlos@email.com', 40))

    cursor.execute("INSERT IGNORE INTO locais (nome, endereco, horario, avaliacao_media) VALUES (%s, %s, %s, %s)", ('Eco Ponto Centro', 'Rua A, 123', '08:00 - 18:00', 4.5))
    cursor.execute("INSERT IGNORE INTO locais (nome, endereco, horario, avaliacao_media) VALUES (%s, %s, %s, %s)", ('Recicla Fácil', 'Av B, 456', '09:00 - 17:00', 4.0))

    cursor.execute("INSERT IGNORE INTO tiposMaterial (nome) VALUES (%s)", ('Plástico',))
    cursor.execute("INSERT IGNORE INTO tiposMaterial (nome) VALUES (%s)", ('Vidro',))
    cursor.execute("INSERT IGNORE INTO tiposMaterial (nome) VALUES (%s)", ('Papel',))
    cursor.execute("INSERT IGNORE INTO tiposMaterial (nome) VALUES (%s)", ('Metal',))
    cursor.execute("INSERT IGNORE INTO tiposMaterial (nome) VALUES (%s)", ('Eletrônico',))

    cursor.execute("INSERT IGNORE INTO locais_materiais (id_local, id_material) VALUES (1,1), (1,2), (2,3), (2,5)")

    cursor.execute("INSERT IGNORE INTO favoritos (id_usuario, id_local) VALUES (1,1), (2,2)")

    conn.commit()
    cursor.close()
    conn.close()

if __name__ == '__main__':
    create_database()
    setup_tables()
    print('Banco MySQL criado e populado.')

