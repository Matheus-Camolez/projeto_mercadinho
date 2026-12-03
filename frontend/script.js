const API_URL = '/api';
// Função para alternar entre as abas horizontais
function mudarAba(nomeAba) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    document.querySelectorAll('.nav-tab').forEach(btn => {
        btn.classList.remove('active');
    });

    document.getElementById(`tab-${nomeAba}`).classList.add('active');

    const botaoAtivo = document.querySelector(
        `.nav-tab[onclick*="'${nomeAba}'"], .nav-tab[onclick*='"${nomeAba}"']`
    );

    if (botaoAtivo) {
        botaoAtivo.classList.add('active');
    }
}

function abrirCadastroProduto() {
    document.getElementById('opcoes-produto-entrada').style.display = 'none';

    mudarAba('produtos');

    document.getElementById('nome_produto').focus();
}

document.addEventListener('DOMContentLoaded', () => {
    carregarCategorias();
    carregarFornecedores();
    carregarProdutosSelect();
    carregarClientesSelect();
    carregarLotesSelect();
    carregarAlertas();
});

// --- PAINEL DE ALERTAS ---

async function carregarAlertas() {
    const painel = document.getElementById('alertas-conteudo');

    try {
        const res = await fetch(`${API_URL}/alertas`);

        if (!res.ok) {
            throw new Error('Não foi possível carregar os alertas.');
        }

        const dados = await res.json();

        const estoqueBaixo = dados.estoque_baixo || [];
        const proximosVencimentos = dados.proximos_vencimentos || [];
        const lotesVencidos = dados.lotes_vencidos || [];

        const totalAlertas =
            estoqueBaixo.length +
            proximosVencimentos.length +
            lotesVencidos.length;

        const formatarData = (data) => {
            if (!data) return 'Não informada';

            const dataObj = new Date(data);

            if (isNaN(dataObj.getTime())) return data;

            return dataObj.toLocaleDateString('pt-BR', {
                timeZone: 'UTC'
            });
        };

        let html = `
            <div class="alertas-dashboard">

                <div class="alertas-resumo">

                    <div class="alerta-indicador critico">
                        <span class="indicador-titulo">Estoque baixo</span>
                        <strong class="indicador-valor">${estoqueBaixo.length}</strong>
                    </div>

                    <div class="alerta-indicador atencao">
                        <span class="indicador-titulo">Próximos do vencimento</span>
                        <strong class="indicador-valor">${proximosVencimentos.length}</strong>
                    </div>

                    <div class="alerta-indicador vencimento">
                        <span class="indicador-titulo">Lotes vencidos</span>
                        <strong class="indicador-valor">${lotesVencidos.length}</strong>
                    </div>

                </div>
        `;

        // ESTOQUE BAIXO
        html += `
            <div class="alerta-grupo">
                <div class="alerta-grupo-cabecalho">
                    <h3>Estoque baixo</h3>
                    <span class="alerta-contador">${estoqueBaixo.length} alerta(s)</span>
                </div>
        `;

        if (estoqueBaixo.length > 0) {
            estoqueBaixo.forEach(p => {
                html += `
                    <div class="alerta-item">
                        <div>
                            <strong>${p.nome_produto}</strong>
                            <div class="alerta-detalhes">
                                Estoque atual: ${p.quantd_estoque} |
                                Estoque mínimo: ${p.estoque_minimo}
                            </div>
                        </div>
                        <span class="alerta-status status-critico">Estoque baixo</span>
                    </div>
                `;
            });
        } else {
            html += `<div class="alerta-vazio">Nenhum produto com estoque baixo.</div>`;
        }

        html += `</div>`;

        // PRÓXIMOS DO VENCIMENTO
        html += `
            <div class="alerta-grupo">
                <div class="alerta-grupo-cabecalho">
                    <h3>Próximos do vencimento</h3>
                    <span class="alerta-contador">${proximosVencimentos.length} alerta(s)</span>
                </div>
        `;

        if (proximosVencimentos.length > 0) {
            proximosVencimentos.forEach(l => {
                html += `
                    <div class="alerta-item">
                        <div>
                            <strong>${l.nome_produto}</strong>
                            <div class="alerta-detalhes">
                                Lote: ${l.numero_lote} |
                                Validade: ${formatarData(l.data_validade)} |
                                Quantidade: ${l.quantidade_lote}
                            </div>
                        </div>
                        <span class="alerta-status status-atencao">Próximo do vencimento</span>
                    </div>
                `;
            });
        } else {
            html += `<div class="alerta-vazio">Nenhum lote próximo do vencimento.</div>`;
        }

        html += `</div>`;

        // LOTES VENCIDOS
        html += `
            <div class="alerta-grupo">
                <div class="alerta-grupo-cabecalho">
                    <h3>Lotes vencidos</h3>
                    <span class="alerta-contador">${lotesVencidos.length} alerta(s)</span>
                </div>
        `;

        if (lotesVencidos.length > 0) {
            lotesVencidos.forEach(l => {
                html += `
                    <div class="alerta-item">
                        <div>
                            <strong>${l.nome_produto}</strong>
                            <div class="alerta-detalhes">
                                Lote: ${l.numero_lote} |
                                Validade: ${formatarData(l.data_validade)} |
                                Quantidade: ${l.quantidade_lote}
                            </div>
                        </div>
                        <span class="alerta-status status-critico">Vencido</span>
                    </div>
                `;
            });
        } else {
            html += `<div class="alerta-vazio">Nenhum lote vencido.</div>`;
        }

        html += `</div>`;

        if (totalAlertas === 0) {
            html += `
                <div class="alerta-vazio">
                    <strong>Estoque em dia!</strong>
                    <p>Nenhum alerta foi identificado no momento.</p>
                </div>
            `;
        }

        html += `</div>`;

        painel.innerHTML = html;

    } catch (erro) {
        console.error('Erro ao carregar alertas:', erro);
        painel.innerHTML = `
            <div class="alerta-vazio">
                Não foi possível carregar os alertas. Verifique se o servidor está funcionando.
            </div>
        `;
    }
}


// Controle do modo de baixa: FEFO ou manual
document.getElementById('modo_baixa').addEventListener('change', () => {
    const modo = document.getElementById('modo_baixa').value;
    const campoLote = document.getElementById('is_codigo_lote');

    campoLote.disabled = modo !== 'manual';
    campoLote.required = modo === 'manual';

    if (modo !== 'manual') {
        campoLote.value = '';
    }

    carregarLotesSelect();
});

// Atualiza os lotes quando o produto for alterado
document.getElementById('is_codigo_produto').addEventListener('change', () => {
    carregarLotesSelect();
});


// --- CARREGAMENTO DE SELECTS ---
async function carregarCategorias() {
    try {
        const res = await fetch(`${API_URL}/categorias`);
        const data = await res.json();

        const lista = document.getElementById('opcoes-categoria');

        lista.innerHTML = '';

        data.forEach(c => {
            const linha = document.createElement('div');
            linha.className = 'categoria-opcao';

            const nome = document.createElement('button');
            nome.type = 'button';
            nome.textContent = c.nome_categoria;
            nome.onclick = () => selecionarCategoria(
                c.codigo_categoria,
                c.nome_categoria
            );

            const excluir = document.createElement('button');
            excluir.type = 'button';
            excluir.textContent = '−';
            excluir.className = 'categoria-excluir';
            excluir.onclick = () => excluirCategoria(
                c.codigo_categoria,
                c.nome_categoria
            );

            linha.appendChild(nome);
            linha.appendChild(excluir);
            lista.appendChild(linha);
        });

        const adicionar = document.createElement('button');
        adicionar.type = 'button';
        adicionar.textContent = '+ Criar nova categoria';
        adicionar.className = 'categoria-nova';
        adicionar.onclick = criarCategoria;

        lista.appendChild(adicionar);

    } catch (e) {
        console.error('Erro ao carregar categorias:', e);
    }
}

function selecionarCategoria(codigo, nome) {
    document.getElementById('codigo_categoria').value = codigo;
    document.getElementById('btn-categoria').innerHTML =
        `${nome} <span>⌄</span>`;

    document.getElementById('opcoes-categoria').style.display = 'none';
}

document.getElementById('btn-categoria').addEventListener('click', () => {
    const lista = document.getElementById('opcoes-categoria');

    lista.style.display =
        lista.style.display === 'none' ? 'block' : 'none';
});

async function criarCategoria() {
    const nome = prompt('Digite o nome da nova categoria:');

    if (!nome || !nome.trim()) return;

    try {
        const res = await fetch(`${API_URL}/categorias`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                nome_categoria: nome.trim()
            })
        });

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Erro ao cadastrar categoria.');
            return;
        }

        await carregarCategorias();

        const categorias = await fetch(`${API_URL}/categorias`);
        const dados = await categorias.json();
        const nova = dados.find(c =>
            c.nome_categoria.toLowerCase() === nome.trim().toLowerCase()
        );

        if (nova) {
            selecionarCategoria(nova.codigo_categoria, nova.nome_categoria);
        }

        alert('Categoria cadastrada com sucesso!');

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
}

async function excluirCategoria(codigo, nome) {
    if (!confirm(`Deseja excluir a categoria "${nome}"?`)) {
        return;
    }

    try {
        const res = await fetch(
            `${API_URL}/categorias/${codigo}`,
            { method: 'DELETE' }
        );

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Erro ao excluir categoria.');
            return;
        }

        alert('Categoria excluída com sucesso!');
        await carregarCategorias();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
}

async function carregarFornecedores() {
    try {
        const res = await fetch(`${API_URL}/fornecedores`);
        const data = await res.json();
        const sel = document.getElementById('codigo_fornecedor');
        sel.innerHTML = '<option value="">Selecione o Fornecedor</option>';
        data.forEach(f => sel.innerHTML += `<option value="${f.codigo_fornec}">${f.nome_fornecedor}</option>`);
    } catch(e) { console.error(e); }
}

async function carregarProdutosSelect() {
    try {
        const res = await fetch(`${API_URL}/produtos`);
        const data = await res.json();

        // SELETOR PERSONALIZADO DE ENTRADAS
        const lista = document.getElementById('lista-produtos-entrada');

        if (lista) {
            lista.innerHTML = '';

            data.forEach(p => {
                const linha = document.createElement('div');
                linha.className = 'produto-opcao';

                const nome = document.createElement('button');
                nome.type = 'button';
                nome.className = 'produto-nome';
                nome.textContent = p.nome_produto;

                nome.onclick = () => {
                    document.getElementById('ie_cod_produto').value =
                        p.codigo_produto;

                    document.getElementById('texto-produto-entrada').textContent =
                        p.nome_produto;

                    document.getElementById('opcoes-produto-entrada').style.display =
                        'none';
                };

                const excluir = document.createElement('button');
                excluir.type = 'button';
                excluir.className = 'produto-excluir';
                excluir.textContent = '−';

                excluir.onclick = () => {
                    excluirProdutoEntrada(
                        p.codigo_produto,
                        p.nome_produto
                    );
                };

                linha.appendChild(nome);
                linha.appendChild(excluir);
                lista.appendChild(linha);
            });

            const adicionar = document.createElement('button');
            adicionar.type = 'button';
            adicionar.className = 'produto-novo';
            adicionar.textContent = '+ Novo Produto';
            adicionar.onclick = abrirCadastroProduto;

            lista.appendChild(adicionar);
        }

        // SELETOR DE PRODUTOS DAS VENDAS
        const selVenda = document.getElementById('is_codigo_produto');

        if (selVenda) {
            selVenda.innerHTML =
                '<option value="">Selecione o Produto</option>';

            data.forEach(p => {
                selVenda.innerHTML +=
                    `<option value="${p.codigo_produto}">${p.nome_produto}</option>`;
            });
        }

        // SELETOR DE PRODUTOS DOS LOTES
        const selLote = document.getElementById('lote_codigo_produto');

        if (selLote) {
            selLote.innerHTML =
                '<option value="">Selecione o Produto</option>';

            data.forEach(p => {
                selLote.innerHTML +=
                    `<option value="${p.codigo_produto}">${p.nome_produto}</option>`;
            });
        }

    } catch (e) {
        console.error('Erro ao carregar produtos:', e);
    }
}

async function excluirProdutoEntrada(codigo, nome) {
    const confirmar = confirm(
        `Deseja realmente inativar o produto "${nome}"?\n\nEle deixará de aparecer nas opções de seleção, mas seu histórico será preservado.`
    );

    if (!confirmar) {
        return;
    }

    try {
        const res = await fetch(
            `${API_URL}/produtos/${codigo}`,
            {
                method: 'DELETE'
            }
        );

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível excluir o produto.');
            return;
        }

        // Limpa a seleção caso seja o produto inativado
        const campoProduto = document.getElementById('ie_cod_produto');

        if (campoProduto.value == codigo) {
            campoProduto.value = '';
            document.getElementById('texto-produto-entrada').textContent =
                'Selecione o Produto';
        }

        alert('Produto inativado com sucesso!');

        await carregarProdutosSelect();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
}

// ABRIR E FECHAR SELETOR DE PRODUTOS
document.getElementById('btn-produto-entrada').addEventListener('click', () => {
    const lista = document.getElementById('opcoes-produto-entrada');

    lista.style.display =
        lista.style.display === 'none' ? 'block' : 'none';

    document.getElementById('pesquisa-produto-entrada').value = '';
    filtrarProdutosEntrada('');
});

// PESQUISAR PRODUTOS
document.getElementById('pesquisa-produto-entrada')
    .addEventListener('input', function () {
        filtrarProdutosEntrada(this.value);
    });

function filtrarProdutosEntrada(termo) {
    const pesquisa = termo.toLowerCase();

    document.querySelectorAll('.produto-opcao').forEach(linha => {
        const nome = linha.querySelector('.produto-nome').textContent;

        linha.style.display = nome.toLowerCase().includes(pesquisa)
            ? 'flex'
            : 'none';
    });
}

async function carregarClientesSelect() {
    try {
        const res = await fetch(`${API_URL}/clientes`);
        const data = await res.json();
        const sel = document.getElementById('saida_codigo_cliente');
        sel.innerHTML = '<option value="">Selecione o Cliente (Opcional)</option>';
        data.forEach(c => sel.innerHTML += `<option value="${c.codigo_cliente}">${c.nome}</option>`);
    } catch(e) { console.error(e); }
}


async function carregarLotesSelect() {
    try {
        const res = await fetch(`${API_URL}/lotes`);
        const data = await res.json();

        const sel = document.getElementById('is_codigo_lote');

        sel.innerHTML = '<option value="">Selecione o Lote</option>';

        // Data atual no formato AAAA-MM-DD
        const hoje = new Date();
        const hojeISO = [
            hoje.getFullYear(),
            String(hoje.getMonth() + 1).padStart(2, '0'),
            String(hoje.getDate()).padStart(2, '0')
        ].join('-');

        // Mantém apenas lotes com estoque e validade vigente
        const lotesValidos = data.filter(l => {
            const validade = new Date(l.data_validade)
                .toISOString()
                .slice(0, 10);

            return Number(l.quantidade_lote) > 0 &&
                   validade >= hojeISO;
        });

        lotesValidos.forEach(l => {
            sel.innerHTML += `
                <option
                    value="${l.codigo_lote}"
                    data-produto-id="${l.codigo_produto}">
                    ${l.nome_produto} | Lote: ${l.numero_lote}
                    | Disponível: ${l.quantidade_lote}
                </option>
            `;
        });

        if (lotesValidos.length === 0) {
            sel.innerHTML = '<option value="">Nenhum lote disponível</option>';
        }

    } catch (e) {
        console.error('Erro ao carregar lotes:', e);
    }
}

// --- MÓDULO 1: PRODUTOS ---

document.getElementById('produto-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const codigoEdicao = document.getElementById('edit_codigo_produto').value;

    const payload = {
        nome_produto: document.getElementById('nome_produto').value,
        marca: document.getElementById('marca').value,
        codigo_barras: document.getElementById('codigo_barras').value,
        codigo_categoria: parseInt(document.getElementById('codigo_categoria').value),
        preco_venda: parseFloat(document.getElementById('preco_venda').value),
        quantd_estoque: parseInt(document.getElementById('quantd_estoque').value),
        estoque_minimo: parseInt(document.getElementById('estoque_minimo').value),
        peso_produto: document.getElementById('peso_produto').value
    };

    const url = codigoEdicao
        ? `${API_URL}/produtos/${codigoEdicao}`
        : `${API_URL}/produtos`;

    const metodo = codigoEdicao ? 'PUT' : 'POST';

    try {
        const res = await fetch(url, {
            method: metodo,
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível salvar o produto.');
            return;
        }

        alert(codigoEdicao
            ? 'Produto atualizado com sucesso!'
            : 'Produto cadastrado com sucesso!');

        cancelarEdicaoProduto();
        carregarProdutos();
        carregarProdutosSelect();
        carregarAlertas();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
});


async function carregarProdutos() {
    try {
        const res = await fetch(`${API_URL}/produtos`);
        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.erro || 'Erro ao carregar produtos.');
        }

        document.querySelector('#tabela-produtos tbody').innerHTML =
            data.map(p => `
                <tr>
                    <td>${p.codigo_produto}</td>
                    <td>${p.nome_produto}</td>
                    <td>${p.marca}</td>
                    <td>${p.nome_categoria || '-'}</td>
                    <td>R$ ${Number(p.preco_venda).toFixed(2)}</td>
                    <td>${p.quantd_estoque}</td>
                    <td>${p.estoque_minimo ?? '-'}</td>
                    <td>
                        <button type="button"
                            onclick="editarProduto(${p.codigo_produto})">
                            Editar
                        </button>

                        <button type="button"
                            onclick="excluirProduto(${p.codigo_produto}, '${String(p.nome_produto).replace(/'/g, "\\'")}')">
                            Excluir
                        </button>
                    </td>
                </tr>
            `).join('');

    } catch (erro) {
        console.error('Erro ao carregar produtos:', erro);
        alert('Não foi possível carregar os produtos.');
    }
}


async function editarProduto(codigo) {
    try {
        const res = await fetch(`${API_URL}/produtos`);
        const produtos = await res.json();

        const produto = produtos.find(
            p => Number(p.codigo_produto) === Number(codigo)
        );

        if (!produto) {
            alert('Produto não encontrado.');
            return;
        }

        document.getElementById('edit_codigo_produto').value = produto.codigo_produto;
        document.getElementById('nome_produto').value = produto.nome_produto;
        document.getElementById('marca').value = produto.marca;
        document.getElementById('codigo_barras').value = produto.codigo_barras;
        document.getElementById('codigo_categoria').value = produto.codigo_categoria;
        document.getElementById('preco_venda').value = produto.preco_venda;
        document.getElementById('estoque_minimo').value = produto.estoque_minimo;
        document.getElementById('peso_produto').value = produto.peso_produto;

        document.getElementById('btn-salvar-produto').textContent =
            'Atualizar Produto';

        document.getElementById('btn-cancelar-edicao').style.display =
            'inline-block';

        document.getElementById('produto-form').scrollIntoView({
            behavior: 'smooth'
        });

    } catch (erro) {
        console.error(erro);
        alert('Erro ao buscar produto.');
    }
}

function cancelarEdicaoProduto() {
    document.getElementById('produto-form').reset();
    document.getElementById('edit_codigo_produto').value = '';

    document.getElementById('btn-salvar-produto').textContent =
        'Salvar Produto';

    document.getElementById('btn-cancelar-edicao').style.display =
        'none';
}

async function excluirProduto(codigo, nome) {
    const confirmar = confirm(
        `Deseja realmente excluir o produto "${nome}"?\n\n` +
        'O produto será inativado e permanecerá no histórico do sistema.'
    );

    if (!confirmar) return;

    try {
        const res = await fetch(
            `${API_URL}/produtos/${codigo}`,
            { method: 'DELETE' }
        );

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível excluir o produto.');
            return;
        }

        alert('Produto inativado com sucesso!');

        carregarProdutos();
        carregarProdutosSelect();
        carregarAlertas();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
}


// --- MÓDULO 2: ENTRADAS E ITENS ---
document.getElementById('entrada-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = { data_entrada: document.getElementById('data_entrada').value, codigo_fornecedor: parseInt(document.getElementById('codigo_fornecedor').value) };
    const res = await fetch(`${API_URL}/entradas`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    if(res.ok) { alert('Cabeçalho de entrada registrado!'); carregarEntradas(); }
});

document.getElementById('item-entrada-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        cod_entrada: parseInt(document.getElementById('ie_cod_entrada').value),
        cod_produto: parseInt(document.getElementById('ie_cod_produto').value),
        quantd_recebida: parseFloat(document.getElementById('quantd_recebida').value),
        preco_compra: parseFloat(document.getElementById('preco_compra').value)
    };
    const res = await fetch(`${API_URL}/itens_entrada`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
    });

    const resultado = await res.json();

    console.log('Dados enviados:', payload);
    console.log('Resposta do servidor:', resultado);

    if (res.ok) {
        alert('Item de entrada registrado com sucesso!');
        carregarItensEntrada();
    } else {
        alert('Erro ao cadastrar: ' + resultado.erro);
    }
        if(res.ok) { alert('Item de entrada registrado com histórico de preço!'); carregarItensEntrada(); }
    });

async function carregarEntradas() {
    const res = await fetch(`${API_URL}/entradas`);
    const data = await res.json();
    document.querySelector('#tabela-entradas tbody').innerHTML = data.map(e => `<tr><td>${e.codigo_entrada}</td><td>${e.data_entrada}</td><td>${e.nome_fornecedor || '-'}</td></tr>`).join('');
}

async function carregarItensEntrada() {
    const res = await fetch(`${API_URL}/itens_entrada`);
    const data = await res.json();
    document.querySelector('#tabela-itens-entrada tbody').innerHTML = data.map(ie => `<tr><td>${ie.cod_entrada}</td><td>${ie.nome_produto || '-'}</td><td>${ie.quantd_recebida}</td><td>R$ ${Number(ie.preco_compra).toFixed(2)}</td></tr>`).join('');
}

// --- MÓDULO 3: LOTES ---
document.getElementById('lote-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        numero_lote: document.getElementById('numero_lote').value,
        data_validade: document.getElementById('data_validade').value,
        quantidade_lote: parseFloat(document.getElementById('quantidade_lote').value),
        codigo_entrada: parseInt(document.getElementById('lote_codigo_entrada').value),
        codigo_produto: parseInt(document.getElementById('lote_codigo_produto').value)
    };
    const res = await fetch(`${API_URL}/lotes`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    if(res.ok) { alert('Lote registrado com sucesso!'); carregarLotes(); carregarLotesSelect(); }
});

async function carregarLotes() {
    const res = await fetch(`${API_URL}/lotes`);
    const data = await res.json();
    document.querySelector('#tabela-lotes tbody').innerHTML = data.map(l => `<tr><td>${l.numero_lote}</td><td>${l.nome_produto || '-'}</td><td>${l.data_validade}</td><td>${l.quantidade_lote}</td><td>${l.codigo_entrada}</td></tr>`).join('');
}

// --- MÓDULO 4: SAÍDAS E ITENS ---
document.getElementById('saida-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = { data_saida: document.getElementById('data_saida').value, codigo_cliente: parseInt(document.getElementById('saida_codigo_cliente').value) || null };
    const res = await fetch(`${API_URL}/saidas`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    if(res.ok) { alert('Cabeçalho de saída registrado!'); carregarSaidas(); }
});



document.getElementById('item-saida-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const codigoSaida = parseInt(
        document.getElementById('is_codigo_saida').value
    );

    const codigoProduto = parseInt(
        document.getElementById('is_codigo_produto').value
    );

    const modo = document.getElementById('modo_baixa').value;

    const selectLote = document.getElementById('is_codigo_lote');

    const quantidade = parseFloat(
        document.getElementById('quantidade_saida').value
    );

    const preco = parseFloat(
        document.getElementById('preco_saida').value
    );

    if (!codigoSaida || !codigoProduto) {
        alert('Informe a venda e o produto.');
        return;
    }

    if (modo === 'manual' && !selectLote.value) {
        alert('Selecione um lote.');
        return;
    }

    const payload = {
        codigo_saida: codigoSaida,
        codigo_produto: codigoProduto,
        quantidade_saida: quantidade,
        preco_saida: preco,
        modo_baixa: modo
    };

    if (modo === 'manual') {
        payload.codigo_lote = parseInt(selectLote.value);
    }

    try {
        const res = await fetch(`${API_URL}/itens_saida`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });

        const resultado = await res.json();

        if (res.ok) {
            alert('Item de saída registrado com sucesso!');

            document.getElementById('item-saida-form').reset();

            carregarItensSaida();
            carregarLotesSelect();
            carregarProdutos();
            carregarAlertas();
        } else {
            alert(resultado.erro || 'Erro ao registrar saída.');
        }
    } catch (erro) {
        console.error('Erro ao registrar saída:', erro);
        alert('Não foi possível conectar ao servidor.');
    }
});



async function carregarSaidas() {
    const res = await fetch(`${API_URL}/saidas`);
    const data = await res.json();
    document.querySelector('#tabela-saidas tbody').innerHTML = data.map(s => `<tr><td>${s.codigo_saida}</td><td>${s.data_saida}</td><td>${s.nome_cliente || 'Cliente Balcão'}</td></tr>`).join('');
}

async function carregarItensSaida() {
    const res = await fetch(`${API_URL}/itens_saida`);
    const data = await res.json();
    document.querySelector('#tabela-itens-saida tbody').innerHTML = data.map(is => `<tr><td>${is.codigo_saida}</td><td>Lote #${is.codigo_lote}</td><td>${is.quantidade_saida}</td><td>R$ ${Number(is.preco_saida).toFixed(2)}</td></tr>`).join('');
}

// --- MÓDULO 5: CLIENTES, DÍVIDAS E PAGAMENTOS ---

document.getElementById('cliente-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const codigoEdicao = document.getElementById('edit_codigo_cliente').value;

    const payload = {
        nome: document.getElementById('cliente_nome').value.trim(),
        contato: document.getElementById('cliente_contato').value.trim()
    };

  const url = codigoEdicao
        ? `${API_URL}/clientes/${codigoEdicao}`
        : `${API_URL}/clientes`;

    const metodo = codigoEdicao ? 'PUT' : 'POST';

    try {
        const res = await fetch(url, {
            method: metodo,
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível salvar o cliente.');
            return;
        }

        alert(codigoEdicao
            ? 'Cliente atualizado com sucesso!'
            : 'Cliente cadastrado com sucesso!');

        cancelarEdicaoCliente();
        carregarClientes();
        carregarClientesSelect();

    } catch (erro) {
        console.error('Erro ao salvar cliente:', erro);
        alert('Erro de comunicação com o servidor.');
    }
});

async function carregarClientes() {
    try {
        const res = await fetch(`${API_URL}/clientes`);
        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.erro || 'Erro ao carregar clientes.');
        }

        document.querySelector('#tabela-clientes tbody').innerHTML =
            data.map(c => `
                <tr>
                    <td>${c.codigo_cliente}</td>
                    <td>${c.nome}</td>
                    <td>${c.contato}</td>
                    <td>
                        <button type="button"
                            onclick="editarCliente(${c.codigo_cliente})">
                            Editar
                        </button>

                        <button onclick='excluirCliente(${c.codigo_cliente}, ${JSON.stringify(c.nome)})'>
                            Excluir
                        </button>
                    </td>
                </tr>
            `).join('');

    } catch (erro) {
        console.error('Erro ao carregar clientes:', erro);
        alert('Não foi possível carregar os clientes.');
    }
}


async function editarCliente(codigo) {
    try {
        const res = await fetch(`${API_URL}/clientes`);
        const clientes = await res.json();

        const cliente = clientes.find(
            c => Number(c.codigo_cliente) === Number(codigo)
        );

        if (!cliente) {
            alert('Cliente não encontrado.');
            return;
        }

        document.getElementById('edit_codigo_cliente').value = cliente.codigo_cliente;
        document.getElementById('cliente_nome').value = cliente.nome;
        document.getElementById('cliente_contato').value = cliente.contato;

        document.getElementById('btn-salvar-cliente').textContent = 'Atualizar Cliente';

        document.getElementById('btn-cancelar-edicao-cliente').style.display =
            'inline-block';

        document.getElementById('cliente-form').scrollIntoView({
            behavior: 'smooth'
        });

    } catch (erro) {
        console.error(erro);
        alert('Erro ao buscar cliente.');
    }
}


function cancelarEdicaoCliente() {
    document.getElementById('cliente-form').reset();
    document.getElementById('edit_codigo_cliente').value = '';

    document.getElementById('btn-salvar-cliente').textContent =
        'Cadastrar Cliente';

    document.getElementById('btn-cancelar-edicao-cliente').style.display =
        'none';
}

async function excluirCliente(codigo, nome) {
    const confirmar = confirm(
        `Deseja realmente inativar o cliente "${nome}"?\n\n` +
        'As vendas antigas serão preservadas.'
    );

    if (!confirmar) return;

    try {
        const res = await fetch(
            `${API_URL}/clientes/${codigo}`,
            { method: 'DELETE' }
        );

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível excluir o cliente.');
            return;
        }

        alert('Cliente inativado com sucesso!');

        carregarClientes();
        carregarClientesSelect();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
}


document.getElementById('divida-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const codigoEdicao = document.getElementById('edit_cod_divida').value;

    const payload = {
        cod_saida: parseInt(document.getElementById('divida_cod_saida').value),
        valor_divida: parseFloat(document.getElementById('valor_divida').value),
        data_divida: document.getElementById('data_divida').value,
        data_vencimento: document.getElementById('data_vencimento').value,
        situacao: document.getElementById('situacao_divida').value
    };

    const url = codigoEdicao
        ? `${API_URL}/dividas/${codigoEdicao}`
        : `${API_URL}/dividas`;

    const metodo = codigoEdicao ? 'PUT' : 'POST';
    try {
        const res = await fetch(url, {
            method: metodo,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível salvar a dívida.');
            return;
        }

        alert(codigoEdicao
            ? 'Dívida atualizada com sucesso!'
            : 'Dívida registrada com sucesso!');

        cancelarEdicaoDivida();
        carregarDividas();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
});

async function carregarDividas() {
    const res = await fetch(`${API_URL}/dividas`);
    const data = await res.json();

    document.querySelector('#tabela-dividas tbody').innerHTML =
        data.map(d => `
            <tr>
                <td>${d.cod_divida}</td>
                <td>${d.cod_saida}</td>
                <td>${d.nome_cliente || '-'}</td>
                <td>R$ ${Number(d.saldo_restante).toFixed(2)}</td>
                <td>${d.data_vencimento}</td>
                <td>${d.situacao_calculada}</td>
                <td>
                    <button type="button"
                        onclick="editarDivida(${d.cod_divida})">
                        Editar
                    </button>

                    <button type="button"
                        onclick='excluirDivida(${d.cod_divida})'>
                        Excluir
                    </button>
                </td>
            </tr>
        `).join('');
}

async function editarDivida(codigo) {
    try {
        const res = await fetch(`${API_URL}/dividas`);
        const dados = await res.json();

        const divida = dados.find(d => d.cod_divida == codigo);

        if (!divida) {
            alert('Dívida não encontrada.');
            return;
        }

        document.getElementById('edit_cod_divida').value = divida.cod_divida;
        document.getElementById('divida_cod_saida').value = divida.cod_saida;
        document.getElementById('valor_divida').value = divida.valor_divida;
        document.getElementById('data_divida').value =
            String(divida.data_divida).substring(0, 10);
        document.getElementById('data_vencimento').value =
            String(divida.data_vencimento).substring(0, 10);
        document.getElementById('situacao_divida').value = divida.situacao;

        document.getElementById('btn-salvar-divida').textContent =
            'Atualizar Dívida';

        document.getElementById('btn-cancelar-edicao-divida').style.display =
            'inline-block';

        document.getElementById('divida-form').scrollIntoView({
            behavior: 'smooth'
        });

    } catch (erro) {
        console.error(erro);
        alert('Erro ao carregar dívida.');
    }
}

function cancelarEdicaoDivida() {
    document.getElementById('divida-form').reset();
    document.getElementById('edit_cod_divida').value = '';

    document.getElementById('btn-salvar-divida').textContent =
        'Registrar Dívida';

    document.getElementById('btn-cancelar-edicao-divida').style.display =
        'none';
}

async function excluirDivida(codigo) {
    if (!confirm(`Deseja realmente inativar a dívida ${codigo}?`)) {
        return;
    }

    try {
       const res = await fetch(
            `${API_URL}/dividas/${codigo}`,
            {
                method: 'DELETE'
            }
        );

        const resultado = await res.json();

        if (!res.ok) {
            alert(resultado.erro || 'Não foi possível excluir a dívida.');
            return;
        }

        alert('Dívida inativada com sucesso!');

        carregarDividas();

    } catch (erro) {
        console.error(erro);
        alert('Erro de comunicação com o servidor.');
    }
}

document.getElementById('pagamento-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const editId = document.getElementById('edit_cod_pagamento').value;
    const payload = {
        cod_divida: parseInt(document.getElementById('pag_cod_divida').value),
        data_pagamento: document.getElementById('data_pagamento').value,
        valor_pago: parseFloat(document.getElementById('valor_pago').value),
        forma_pagamento: document.getElementById('forma_pagamento').value
    };
   const url = editId
        ? `${API_URL}/pagamentos/${editId}`
        : `${API_URL}/pagamentos`;
    const metodo = editId ? 'PUT' : 'POST';
    const res = await fetch(url, { method: metodo, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    if(res.ok) { 
        alert(editId ? 'Pagamento atualizado!' : 'Pagamento registrado!'); 
        document.getElementById('pagamento-form').reset();
        document.getElementById('edit_cod_pagamento').value = '';
        document.getElementById('btn-salvar-pagamento').textContent = 'Registrar Pagamento';
        carregarPagamentos(); 
    }
});

async function carregarPagamentos() {
    const res = await fetch(`${API_URL}/pagamentos`);
    const data = await res.json();
    document.querySelector('#tabela-pagamentos tbody').innerHTML = data.map(p => {
        const dataFormatada = new Date(p.data_pagamento).toISOString().split('T')[0];
        return `<tr><td>${p.cod_pagamento}</td><td>${p.cod_divida}</td><td>${dataFormatada}</td><td>R$ ${Number(p.valor_pago).toFixed(2)}</td><td>${p.forma_pagamento}</td><td><button onclick="prepararEdicao(${p.cod_pagamento}, ${p.cod_divida}, '${dataFormatada}', ${p.valor_pago}, '${p.forma_pagamento}')" style="background:#f59e0b; color:#fff; border:none; padding:5px 10px; border-radius:4px; cursor:pointer;">Editar</button></td></tr>`;
    }).join('');
}

function prepararEdicao(cod, divida, data, valor, forma) {
    document.getElementById('edit_cod_pagamento').value = cod;
    document.getElementById('pag_cod_divida').value = divida;
    document.getElementById('data_pagamento').value = data;
    document.getElementById('valor_pago').value = valor;
    document.getElementById('forma_pagamento').value = forma;
    document.getElementById('btn-salvar-pagamento').textContent = 'Atualizar Pagamento #' + cod;
    mudarAba('pagamentos');
}
