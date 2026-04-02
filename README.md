# Site de Reciclagem - Exemplo Flask + SQLite + Front-end

Projeto de exemplo para iniciar um backend em Python/Flask com banco de dados SQLite e frontend em HTML/JS com Bootstrap.

## Estrutura de arquivos

- `app.py` - aplicação Flask e API (MySQL)
- `setup_db.py` - criação e popularização inicial do banco `reciclagemDB` (MySQL)
- `reciclagemDB` - banco MySQL (criado por `setup_db.py`)
- `index.html` - página principal Front-end (Bootstrap + JS)
- `index.css` - estilo adicional
- `index.js` - lógica cliente (fetch API)
- `requirements.txt` - dependências Python

## Instalação

1. Instale MySQL:
   - Baixe e instale MySQL Community Server de https://dev.mysql.com/downloads/mysql/
   - Durante instalação, crie um usuário root com senha (anote a senha)
   - Inicie o serviço MySQL (no Windows, vá em Serviços e inicie "MySQL80" ou similar)
2. Abra terminal na pasta do projeto
3. Crie e ative ambiente virtual (recomendado):
   - `python -m venv venv`
   - `venv\Scripts\activate` (Windows)
4. Instale dependências:
   - `pip install -r requirements.txt`
5. Gere banco de dados:
   - `python setup_db.py` (ou `py setup_db.py` no Windows)

## Execução

1. Rode servidor Flask:
   - `python app.py`
2. Acesse no navegador:
   - `http://127.0.0.1:5000/`
3. Use o formulário para adicionar locais de coleta e veja a lista ser atualizada.

## API

- `GET /api/locais` - lista todos os locais
- `GET /api/locais?tipo_material=X` - filtra por tipo de material
- `POST /api/locais` - adiciona local (requer token)
- `PUT /api/locais/<id>` - atualiza local (requer token)
- `DELETE /api/locais/<id>` - exclui local (requer token)
- `GET /api/tipos_material` - lista tipos de material

Corpo JSON para POST/PUT: `{ "nome": "Eco Ponto", "endereco": "Rua A, 123", "horario": "08:00-18:00", "latitude": -23.55, "longitude": -46.63 }`

## Observações

- O mais simples é manter o Flask servindo o frontend com `@app.route('/')`.
- Dados são persistidos em MySQL `reciclagemDB`.
- O projeto é ideal para estudar CRUD e arquitetura básica (front, backend, banco).
- Token padrão: `meu-token-seguro` (configure em `app.py` ou env var `API_TOKEN`)

## Melhorias possíveis (implementadas)

- Adicionar endpoints `PUT /api/locais/<id>` e `DELETE /api/locais/<id>` (implementado).
- Validar dados no front-end (implementado).
- Adicionar filtro por `tipo_material` (implementado).
- Integrar mapa com Mapbox/Leaflet (implementado;
  - se TOKEN MapaBox estiver disponível, usar Mapbox;
  - fallback para OpenStreetMap via Leaflet).
  - geolocalização simulada usando índice para visualização de marcadores.

