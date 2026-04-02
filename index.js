let editingId = null;
let map = null;
let markersLayer = null;

function exibirMsg(texto, tipo = 'success') {
    const msg = document.getElementById('msg');
    msg.textContent = texto;
    msg.style.color = tipo === 'success' ? 'green' : 'red';
}

function getToken() {
    return document.getElementById('token').value.trim();
}

function getHeaders() {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json'
    };
    if (token) headers['X-API-KEY'] = token;
    return headers;
}

function limparFormulario() {
    document.getElementById('nome').value = '';
    document.getElementById('endereco').value = '';
    document.getElementById('horario').value = '';
    document.getElementById('latitude').value = '';
    document.getElementById('longitude').value = '';
    editingId = null;
    document.getElementById('editInfo').textContent = '';
}

function validarFormulario(nome, endereco) {
    if (!nome || !endereco) {
        exibirMsg('Preencha nome e endereço.', 'error');
        return false;
    }
    if (nome.length < 3 || endereco.length < 5) {
        exibirMsg('Nome >=3, endereço >=5 caracteres.', 'error');
        return false;
    }
    if (!getToken()) {
        exibirMsg('Informe o token.', 'error');
        return false;
    }
    return true;
}

function iniciarMapa() {
    if (map) return;

    map = L.map('map').setView([-23.5505, -46.6333], 12);
    markersLayer = L.layerGroup().addTo(map);

    const mapboxToken = '';

    const tileUrl = mapboxToken
        ? `https://api.mapbox.com/styles/v1/{id}/tiles/{z}/{x}/{y}?access_token=${mapboxToken}`
        : 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';

    const tileOpts = mapboxToken
        ? { attribution: 'Mapbox', maxZoom: 18, id: 'mapbox/streets-v11', tileSize: 512, zoomOffset: -1 }
        : { attribution: '© OpenStreetMap contributors', maxZoom: 18 };

    L.tileLayer(tileUrl, tileOpts).addTo(map);
}

function atualizarMapa(locais) {
    iniciarMapa();
    markersLayer.clearLayers();

    locais.forEach((local, i) => {
        let lat = local.latitude || -23.55 + (i * 0.01);
        let lng = local.longitude || -46.63 + (i * 0.01);
        const marker = L.marker([lat, lng]);
        marker.bindPopup(`<b>${local.nome}</b><br>${local.endereco}<br>${local.horario || 'Horário não informado'}`);
        markersLayer.addLayer(marker);
    });

    if (locais.length > 0) {
        const first = locais[0];
        const lat = first.latitude || -23.55;
        const lng = first.longitude || -46.63;
        map.setView([lat, lng], 12);
    }
}

async function buscarLocais() {
    const filtro = document.getElementById('filtro').value.trim();
    let url = '/api/locais';
    if (filtro) {
        url += `?tipo_material=${encodeURIComponent(filtro)}`;
    }

    const resposta = await fetch(url);
    const locais = await resposta.json();
    const lista = document.getElementById('locais');
    lista.innerHTML = '';

    if (!Array.isArray(locais) || locais.length === 0) {
        lista.innerHTML = '<li class="list-group-item">Nenhum local encontrado.</li>';
        atualizarMapa([]);
        return;
    }

    locais.forEach(local => {
        const li = document.createElement('li');
        li.className = 'list-group-item d-flex justify-content-between align-items-start';

        const info = document.createElement('span');
        info.textContent = `${local.id_local}: ${local.nome} - ${local.endereco} (${local.horario || 'N/A'})`;

        const btns = document.createElement('span');

        const btnEditar = document.createElement('button');
        btnEditar.className = 'btn btn-sm btn-outline-primary me-2';
        btnEditar.textContent = 'Editar';
        btnEditar.addEventListener('click', () => {
            editingId = local.id_local;
            document.getElementById('nome').value = local.nome;
            document.getElementById('endereco').value = local.endereco;
            document.getElementById('horario').value = local.horario || '';
            document.getElementById('latitude').value = local.latitude || '';
            document.getElementById('longitude').value = local.longitude || '';
            document.getElementById('editInfo').textContent = `Editando id ${local.id_local}`;
        });

        const btnExcluir = document.createElement('button');
        btnExcluir.className = 'btn btn-sm btn-outline-danger';
        btnExcluir.textContent = 'Excluir';
        btnExcluir.addEventListener('click', () => deletarLocal(local.id_local));

        btns.appendChild(btnEditar);
        btns.appendChild(btnExcluir);
        li.appendChild(info);
        li.appendChild(btns);

        lista.appendChild(li);
    });

    atualizarMapa(locais);
}

async function salvarLocal() {
    const nome = document.getElementById('nome').value.trim();
    const endereco = document.getElementById('endereco').value.trim();
    const horario = document.getElementById('horario').value.trim();
    const latitude = document.getElementById('latitude').value.trim();
    const longitude = document.getElementById('longitude').value.trim();

    if (!validarFormulario(nome, endereco)) {
        return;
    }

    const payload = { nome, endereco, horario, latitude: latitude || null, longitude: longitude || null };
    const method = editingId ? 'PUT' : 'POST';
    const url = editingId ? `/api/locais/${editingId}` : '/api/locais';

    const resposta = await fetch(url, {
        method,
        headers: getHeaders(),
        body: JSON.stringify(payload)
    });

    const data = await resposta.json().catch(() => null);

    if (resposta.ok) {
        exibirMsg(editingId ? 'Local atualizado.' : 'Local salvo.');
        alert(editingId ? 'Local atualizado com sucesso!' : 'Local salvo com sucesso!');
        limparFormulario();
        buscarLocais();
    } else {
        exibirMsg(data?.error || 'Erro.', 'error');
    }
}

async function deletarLocal(id) {
    const token = getToken();
    if (!token) {
        exibirMsg('Token necessário.', 'error');
        return;
    }

    if (!confirm(`Excluir local id ${id}?`)) {
        return;
    }

    const resposta = await fetch(`/api/locais/${id}`, {
        method: 'DELETE',
        headers: {'X-API-KEY': token}
    });

    if (resposta.status === 204) {
        exibirMsg('Local excluído.');
        if (editingId === id) limparFormulario();
        buscarLocais();
    } else {
        const data = await resposta.json().catch(() => null);
        exibirMsg(data?.error || 'Erro ao excluir.', 'error');
    }
}

document.getElementById('btnSalvar').addEventListener('click', salvarLocal);
document.getElementById('btnCancelar').addEventListener('click', event => {
    event.preventDefault();
    limparFormulario();
    exibirMsg('Edição cancelada.', 'success');
});
document.getElementById('filtro').addEventListener('input', buscarLocais);
window.addEventListener('load', buscarLocais);
document.getElementById('btnCancelar').addEventListener('click', event => {
    event.preventDefault();
    limparFormulario();
    exibirMsg('Edição cancelada.', 'success');
});
document.getElementById('filtro').addEventListener('input', buscarPontos);
window.addEventListener('load', buscarPontos);
