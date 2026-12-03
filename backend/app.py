from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import pymysql
import os
from dotenv import load_dotenv
from decimal import Decimal, InvalidOperation


load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

frontend_dir = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../frontend")
)

print("PASTA FRONTEND:", frontend_dir)
print("ARQUIVOS ENCONTRADOS:", os.listdir(frontend_dir))

app = Flask(
    __name__,
    static_folder=frontend_dir,
    static_url_path=""
)

CORS(app)

def conectar_banco():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor
    ) 

@app.route("/", methods=["GET"])
def home():
    return send_from_directory(frontend_dir, "index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "mensagem": "API do Sistema de Controle de Estoque rodando com sucesso!"
    })

# ==================== 1. CATEGORIAS E PRODUTOS ====================
@app.route("/api/categorias", methods=["GET"])
def listar_categorias():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            cursor.execute("SELECT * FROM Categoria;")
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route("/api/categorias", methods=["POST"])
def cadastrar_categoria():
    try:
        dados = request.json
        nome = dados.get("nome_categoria", "").strip()

        if not nome:
            return jsonify({"erro": "Informe o nome da categoria."}), 400

        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            cursor.execute(
                "INSERT INTO Categoria (nome_categoria) VALUES (%s)",
                (nome,)
            )
            conexao.commit()

        conexao.close()

        return jsonify({"mensagem": "Categoria cadastrada com sucesso!"}), 201

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route("/api/categorias/<int:codigo_categoria>", methods=["DELETE"])
def excluir_categoria(codigo_categoria):
    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            # Verifica se existem produtos vinculados à categoria
            cursor.execute(
                "SELECT COUNT(*) AS total FROM Produto WHERE codigo_categoria = %s",
                (codigo_categoria,)
            )

            resultado = cursor.fetchone()

            if resultado["total"] > 0:
                conexao.close()
                return jsonify({
                    "erro": "Não é possível excluir esta categoria porque existem produtos vinculados a ela."
                }), 400

            cursor.execute(
                "DELETE FROM Categoria WHERE codigo_categoria = %s",
                (codigo_categoria,)
            )

            conexao.commit()

        conexao.close()

        return jsonify({"mensagem": "Categoria excluída com sucesso!"}), 200

    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@app.route("/api/produtos", methods=["GET"])
def listar_produtos():
    conexao = None
    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            sql = """
                SELECT p.*, c.nome_categoria
                FROM Produto p
                LEFT JOIN Categoria c
                    ON p.codigo_categoria = c.codigo_categoria
                WHERE p.ativo = 1;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()

        return jsonify(dados), 200

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

    finally:
        if conexao:
            conexao.close()


@app.route('/api/produtos', methods=['POST'])
def cadastrar_produto():
    dados = request.get_json()

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        # Se o estoque não for informado, inicia em zero
        estoque = dados.get('quantd_estoque')

        if estoque is None or estoque == '':
            estoque = 0

        sql = """
            INSERT INTO Produto
            (nome_produto, marca, preco_venda, quantd_estoque,
             codigo_barras, codigo_categoria, estoque_minimo, peso_produto)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            dados.get('nome_produto'),
            dados.get('marca'),
            dados.get('preco_venda'),
            estoque,
            dados.get('codigo_barras'),
            dados.get('codigo_categoria'),
            dados.get('estoque_minimo'),
            dados.get('peso_produto')
        ))

        conexao.commit()
        cursor.close()
        conexao.close()

        return jsonify({
            'mensagem': 'Produto cadastrado com sucesso!'
        }), 201

    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/produtos/<int:codigo_produto>', methods=['PUT'])
def editar_produto(codigo_produto):
    dados = request.get_json(silent=True) or {}
    conexao = None

    try:
        campos = (
            'nome_produto',
            'marca',
            'preco_venda',
            'quantd_estoque',
            'codigo_barras',
            'codigo_categoria',
            'estoque_minimo',
            'peso_produto'
        )

        if any(dados.get(campo) is None for campo in campos):
            return jsonify({'erro': 'Preencha todos os campos obrigatórios.'}), 400

        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            cursor.execute("""
                SELECT codigo_produto
                FROM Produto
                WHERE codigo_produto = %s AND ativo = 1
            """, (codigo_produto,))

            if not cursor.fetchone():
                return jsonify({'erro': 'Produto não encontrado ou inativo.'}), 404

            cursor.execute("""
                UPDATE Produto
                SET nome_produto = %s,
                    marca = %s,
                    preco_venda = %s,
                    quantd_estoque = %s,
                    codigo_barras = %s,
                    codigo_categoria = %s,
                    estoque_minimo = %s,
                    peso_produto = %s
                WHERE codigo_produto = %s AND ativo = 1
            """, (
                dados['nome_produto'],
                dados['marca'],
                dados['preco_venda'],
                dados['quantd_estoque'],
                dados['codigo_barras'],
                dados['codigo_categoria'],
                dados['estoque_minimo'],
                dados['peso_produto'],
                codigo_produto
            ))

        conexao.commit()

        return jsonify({'mensagem': 'Produto atualizado com sucesso!'}), 200

    except Exception as e:
        if conexao:
            conexao.rollback()
        return jsonify({'erro': str(e)}), 500

    finally:
        if conexao:
            conexao.close()


@app.route('/api/produtos/<int:codigo_produto>', methods=['DELETE'])
def excluir_produto(codigo_produto):
    conexao = None

    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            cursor.execute("""
                UPDATE Produto
                SET ativo = 0
                WHERE codigo_produto = %s AND ativo = 1
            """, (codigo_produto,))

            if cursor.rowcount == 0:
                return jsonify({
                    'erro': 'Produto não encontrado ou já inativo.'
                }), 404

        conexao.commit()

        return jsonify({
            'mensagem': 'Produto excluído com sucesso!'
        }), 200

    except Exception as e:
        if conexao:
            conexao.rollback()
        return jsonify({'erro': str(e)}), 500

    finally:
        if conexao:
            conexao.close()

# ==================== 2. FORNECEDORES E ENTRADAS ====================
@app.route("/api/fornecedores", methods=["GET"])
def listar_fornecedores():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            cursor.execute("SELECT * FROM Fornecedor;")
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route("/api/entradas", methods=["GET"])
def listar_entradas():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT e.*, f.nome_fornecedor 
                FROM Entrada e
                LEFT JOIN Fornecedor f ON e.codigo_fornecedor = f.codigo_fornec;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/api/entradas', methods=['POST'])
def cadastrar_entrada():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = "INSERT INTO Entrada (data_entrada, codigo_fornecedor) VALUES (%s, %s)"
        cursor.execute(sql, (dados.get('data_entrada'), dados.get('codigo_fornecedor')))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Entrada registrada com sucesso!'}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route("/api/itens_entrada", methods=["GET"])
def listar_itens_entrada():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT ie.*, p.nome_produto 
                FROM Item_Entrada ie
                LEFT JOIN Produto p ON ie.cod_produto = p.codigo_produto;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@app.route('/api/itens_entrada', methods=['POST'])
def cadastrar_item_entrada():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        # 1. Registrar o item na entrada
        sql = """
            INSERT INTO Item_Entrada
            (cod_entrada, cod_produto, quantd_recebida, preco_compra)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(sql, (
            dados.get('cod_entrada'),
            dados.get('cod_produto'),
            dados.get('quantd_recebida'),
            dados.get('preco_compra')
        ))

        # 2. Atualizar automaticamente o estoque do produto
        sql_estoque = """
            UPDATE Produto
            SET quantd_estoque = COALESCE(quantd_estoque, 0) + %s
            WHERE codigo_produto = %s
        """

        cursor.execute(sql_estoque, (
            dados.get('quantd_recebida'),
            dados.get('cod_produto')
        ))

        # 3. Salvar as duas operações
        conexao.commit()

        cursor.close()
        conexao.close()

        return jsonify({
            'mensagem': 'Item de entrada registrado e estoque atualizado com sucesso!'
        }), 201

    except Exception as e:
        return jsonify({'erro': str(e)}), 500

# ==================== 3. LOTES E VALIDADE ====================
@app.route("/api/lotes", methods=["GET"])
def listar_lotes():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT l.*, p.nome_produto 
                FROM Lote l
                LEFT JOIN Produto p ON l.codigo_produto = p.codigo_produto;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/api/lotes', methods=['POST'])
def cadastrar_lote():
    dados = request.get_json(silent=True) or {}

    conexao = None

    try:
        numero_lote = dados.get('numero_lote')
        data_validade = dados.get('data_validade')
        codigo_entrada = dados.get('codigo_entrada')
        codigo_produto = dados.get('codigo_produto')

        if not all([numero_lote, data_validade, codigo_entrada, codigo_produto]):
            return jsonify({'erro': 'Preencha todos os campos do lote.'}), 400

        try:
            quantidade = Decimal(str(dados.get('quantidade_lote')))
        except (InvalidOperation, TypeError, ValueError):
            return jsonify({'erro': 'Quantidade inválida.'}), 400

        if quantidade <= 0:
            return jsonify({'erro': 'A quantidade do lote deve ser maior que zero.'}), 400

        conexao = conectar_banco()
        conexao.begin()

        with conexao.cursor() as cursor:

            # Verifica se existe o item correspondente na entrada
            cursor.execute("""
                SELECT quantd_recebida
                FROM Item_Entrada
                WHERE cod_entrada = %s
                  AND cod_produto = %s
                FOR UPDATE
            """, (codigo_entrada, codigo_produto))

            item = cursor.fetchone()

            if not item:
                conexao.rollback()
                return jsonify({
                    'erro': 'Não existe esse produto vinculado à entrada informada.'
                }), 400

            quantidade_recebida = Decimal(str(item['quantd_recebida']))

            # Soma os lotes já cadastrados para esse item da entrada
            cursor.execute("""
                SELECT COALESCE(SUM(quantidade_lote), 0) AS total_lotes
                FROM Lote
                WHERE codigo_entrada = %s
                  AND codigo_produto = %s
            """, (codigo_entrada, codigo_produto))

            resultado = cursor.fetchone()
            total_lotes = Decimal(str(resultado['total_lotes']))

            if total_lotes + quantidade > quantidade_recebida:
                conexao.rollback()
                return jsonify({
                    'erro': (
                        f'Quantidade excedida. Recebido: {quantidade_recebida}. '
                        f'Já registrado em lotes: {total_lotes}.'
                    )
                }), 400

            # Registra o lote
            cursor.execute("""
                INSERT INTO Lote
                (numero_lote, data_validade, quantidade_lote,
                 codigo_entrada, codigo_produto)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                numero_lote,
                data_validade,
                quantidade,
                codigo_entrada,
                codigo_produto
            ))

            # Recalcula o estoque total do produto pela soma dos lotes
            cursor.execute("""
                SELECT COALESCE(SUM(quantidade_lote), 0) AS estoque_total
                FROM Lote
                WHERE codigo_produto = %s
            """, (codigo_produto,))

            estoque = cursor.fetchone()['estoque_total']

            cursor.execute("""
                UPDATE Produto
                SET quantd_estoque = %s
                WHERE codigo_produto = %s
            """, (estoque, codigo_produto))

        conexao.commit()

        return jsonify({
            'mensagem': 'Lote cadastrado e estoque atualizado com sucesso!',
            'estoque_atualizado': str(estoque)
        }), 201

    except Exception as e:
        if conexao:
            conexao.rollback()

        return jsonify({'erro': str(e)}), 500

    finally:
        if conexao:
            conexao.close()


# ==================== 4. SAÍDAS DE ESTOQUE ====================
@app.route("/api/saidas", methods=["GET"])
def listar_saidas():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT s.*, c.nome as nome_cliente 
                FROM Saída s
                LEFT JOIN Cliente c ON s.codigo_cliente = c.codigo_cliente;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/api/saidas', methods=['POST'])
def cadastrar_saida():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = "INSERT INTO Saída (data_saida, codigo_cliente) VALUES (%s, %s)"
        cursor.execute(sql, (dados.get('data_saida'), dados.get('codigo_cliente')))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Saída registrada com sucesso!'}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route("/api/itens_saida", methods=["GET"])
def listar_itens_saida():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT isai.*, l.numero_lote 
                FROM Item_Saída isai
                LEFT JOIN Lote l ON isai.codigo_lote = l.codigo_lote;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@app.route('/api/itens_saida', methods=['POST'])
def cadastrar_item_saida():
    dados = request.get_json(silent=True) or {}
    conexao = None

    try:
        codigo_saida = dados.get('codigo_saida')
        codigo_produto = dados.get('codigo_produto')
        modo = dados.get('modo_baixa', 'manual')
        codigo_lote = dados.get('codigo_lote')

        if not codigo_saida or not codigo_produto:
            return jsonify({'erro': 'Informe a venda e o produto.'}), 400

        if modo not in ('manual', 'fefo'):
            return jsonify({'erro': 'Modo de baixa inválido.'}), 400

        try:
            quantidade = Decimal(str(dados.get('quantidade_saida')))
            preco = Decimal(str(dados.get('preco_saida')))
        except (InvalidOperation, TypeError, ValueError):
            return jsonify({'erro': 'Quantidade ou preço inválido.'}), 400

        if quantidade <= 0 or preco < 0:
            return jsonify({'erro': 'Informe quantidade positiva e preço válido.'}), 400

        conexao = conectar_banco()
        conexao.begin()

        lotes_utilizados = []

        with conexao.cursor() as cursor:

            # Confirma que a venda existe
            cursor.execute("""
                SELECT codigo_saida
                FROM `Saída`
                WHERE codigo_saida = %s
                FOR UPDATE
            """, (codigo_saida,))

            if not cursor.fetchone():
                conexao.rollback()
                return jsonify({'erro': 'Venda não encontrada.'}), 404

            # Bloqueia o produto durante a operação
            cursor.execute("""
                SELECT codigo_produto
                FROM Produto
                WHERE codigo_produto = %s
                FOR UPDATE
            """, (codigo_produto,))

            if not cursor.fetchone():
                conexao.rollback()
                return jsonify({'erro': 'Produto não encontrado.'}), 404

            if modo == 'manual':
                if not codigo_lote:
                    conexao.rollback()
                    return jsonify({'erro': 'Selecione um lote.'}), 400

                cursor.execute("""
                    SELECT codigo_lote, numero_lote,
                           quantidade_lote, data_validade
                    FROM Lote
                    WHERE codigo_lote = %s
                      AND codigo_produto = %s
                      AND quantidade_lote > 0
                      AND data_validade >= CURDATE()
                    FOR UPDATE
                """, (codigo_lote, codigo_produto))

                lote = cursor.fetchone()

                if not lote:
                    conexao.rollback()
                    return jsonify({
                        'erro': 'Lote indisponível, vencido ou pertencente a outro produto.'
                    }), 400

                disponivel = Decimal(str(lote['quantidade_lote']))

                if quantidade > disponivel:
                    conexao.rollback()
                    return jsonify({
                        'erro': f'Estoque insuficiente no lote. Disponível: {disponivel}.'
                    }), 400

                lotes_utilizados.append({
                    'codigo_lote': lote['codigo_lote'],
                    'quantidade': quantidade
                })

            else:
                # FEFO: primeiro os lotes com vencimento mais próximo
                cursor.execute("""
                    SELECT codigo_lote, numero_lote,
                           quantidade_lote, data_validade
                    FROM Lote
                    WHERE codigo_produto = %s
                      AND quantidade_lote > 0
                      AND data_validade >= CURDATE()
                    ORDER BY data_validade ASC, codigo_lote ASC
                    FOR UPDATE
                """, (codigo_produto,))

                lotes = cursor.fetchall()
                restante = quantidade

                for lote in lotes:
                    disponivel = Decimal(str(lote['quantidade_lote']))
                    retirar = min(restante, disponivel)

                    if retirar > 0:
                        lotes_utilizados.append({
                            'codigo_lote': lote['codigo_lote'],
                            'quantidade': retirar
                        })

                        restante -= retirar

                    if restante == 0:
                        break

                if restante > 0:
                    conexao.rollback()
                    return jsonify({
                        'erro': 'Estoque disponível insuficiente para concluir a venda.',
                        'quantidade_faltante': str(restante)
                    }), 400

            # Registra e baixa todos os lotes na mesma transação
            for item in lotes_utilizados:

                cursor.execute("""
                    UPDATE Lote
                    SET quantidade_lote = quantidade_lote - %s
                    WHERE codigo_lote = %s
                      AND quantidade_lote >= %s
                """, (
                    item['quantidade'],
                    item['codigo_lote'],
                    item['quantidade']
                ))

                if cursor.rowcount != 1:
                    raise Exception('Não foi possível atualizar a quantidade do lote.')

                cursor.execute("""
                    INSERT INTO `Item_Saída`
                    (codigo_saida, quantidade_saida, preco_saida, codigo_lote)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        quantidade_saida = quantidade_saida + VALUES(quantidade_saida),
                        preco_saida = VALUES(preco_saida)
                """, (
                    codigo_saida,
                    item['quantidade'],
                    preco,
                    item['codigo_lote']
                ))

            # Recalcula o estoque total do produto
            cursor.execute("""
                SELECT COALESCE(SUM(quantidade_lote), 0) AS estoque_total
                FROM Lote
                WHERE codigo_produto = %s
            """, (codigo_produto,))

            estoque = cursor.fetchone()['estoque_total']

            cursor.execute("""
                UPDATE Produto
                SET quantd_estoque = %s
                WHERE codigo_produto = %s
            """, (estoque, codigo_produto))

        conexao.commit()

        return jsonify({
            'mensagem': 'Saída registrada e estoque atualizado!',
            'estoque_atualizado': str(estoque),
            'lotes_utilizados': [
                {
                    'codigo_lote': item['codigo_lote'],
                    'quantidade': str(item['quantidade'])
                }
                for item in lotes_utilizados
            ]
        }), 201

    except Exception as e:
        if conexao:
            conexao.rollback()

        return jsonify({'erro': str(e)}), 500

    finally:
        if conexao:
            conexao.close()



# ==================== ALERTAS DE ESTOQUE E VALIDADE ====================
@app.route("/api/alertas", methods=["GET"])
def listar_alertas():
    conexao = None

    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:

            # 1. Produtos com estoque baixo
            cursor.execute("""
                SELECT
                    codigo_produto,
                    nome_produto,
                    quantd_estoque,
                    estoque_minimo
                FROM Produto
                WHERE quantd_estoque <= estoque_minimo
                ORDER BY quantd_estoque ASC
            """)
            estoque_baixo = cursor.fetchall()

            # 2. Lotes próximos do vencimento (30 dias)
            cursor.execute("""
                SELECT
                    l.codigo_lote,
                    l.numero_lote,
                    l.data_validade,
                    l.quantidade_lote,
                    p.nome_produto
                FROM Lote l
                INNER JOIN Produto p
                    ON l.codigo_produto = p.codigo_produto
                WHERE l.quantidade_lote > 0
                  AND l.data_validade >= CURDATE()
                  AND l.data_validade <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
                ORDER BY l.data_validade ASC
            """)
            proximos_vencimentos = cursor.fetchall()

            # 3. Lotes vencidos com estoque disponível
            cursor.execute("""
                SELECT
                    l.codigo_lote,
                    l.numero_lote,
                    l.data_validade,
                    l.quantidade_lote,
                    p.nome_produto
                FROM Lote l
                INNER JOIN Produto p
                    ON l.codigo_produto = p.codigo_produto
                WHERE l.quantidade_lote > 0
                  AND l.data_validade < CURDATE()
                ORDER BY l.data_validade ASC
            """)
            lotes_vencidos = cursor.fetchall()

        return jsonify({
            "estoque_baixo": estoque_baixo,
            "proximos_vencimentos": proximos_vencimentos,
            "lotes_vencidos": lotes_vencidos
        }), 200

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

    finally:
        if conexao:
            conexao.close()


# ==================== 5. CLIENTES, DÍVIDAS E PAGAMENTOS ====================
@app.route("/api/clientes", methods=["GET"])
def listar_clientes():
    conexao = None
    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            cursor.execute("""
                SELECT codigo_cliente, nome, contato
                FROM Cliente
                WHERE ativo = 1
                ORDER BY nome
            """)
            dados = cursor.fetchall()

        return jsonify(dados), 200

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

    finally:
        if conexao:
            conexao.close()

@app.route('/api/clientes', methods=['POST'])
def cadastrar_cliente():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = "INSERT INTO Cliente (nome, contato) VALUES (%s, %s)"
        cursor.execute(sql, (dados.get('nome'), dados.get('contato')))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Cliente cadastrado com sucesso!'}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500


@app.route('/api/clientes/<int:codigo_cliente>', methods=['PUT'])
def editar_cliente(codigo_cliente):
    dados = request.get_json(silent=True) or {}
    conexao = None

    nome = dados.get('nome')
    contato = dados.get('contato')

    if not nome or not contato:
        return jsonify({
            'erro': 'Informe o nome e o contato do cliente.'
        }), 400

    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            cursor.execute("""
                UPDATE Cliente
                SET nome = %s, contato = %s
                WHERE codigo_cliente = %s AND ativo = 1
            """, (nome, contato, codigo_cliente))

            if cursor.rowcount == 0:
                cursor.execute("""
                    SELECT codigo_cliente
                    FROM Cliente
                    WHERE codigo_cliente = %s AND ativo = 1
                """, (codigo_cliente,))

                if not cursor.fetchone():
                    return jsonify({
                        'erro': 'Cliente não encontrado ou inativo.'
                    }), 404

        conexao.commit()

        return jsonify({
            'mensagem': 'Cliente atualizado com sucesso!'
        }), 200

    except Exception as e:
        if conexao:
            conexao.rollback()
        return jsonify({'erro': str(e)}), 500

    finally:
        if conexao:
            conexao.close()


@app.route('/api/clientes/<int:codigo_cliente>', methods=['DELETE'])
def excluir_cliente(codigo_cliente):
    conexao = None

    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            cursor.execute("""
                UPDATE Cliente
                SET ativo = 0
                WHERE codigo_cliente = %s AND ativo = 1
            """, (codigo_cliente,))

            if cursor.rowcount == 0:
                return jsonify({
                    'erro': 'Cliente não encontrado ou já inativo.'
                }), 404

        conexao.commit()

        return jsonify({
            'mensagem': 'Cliente inativado com sucesso!'
        }), 200

    except Exception as e:
        if conexao:
            conexao.rollback()
        return jsonify({'erro': str(e)}), 500

    finally:
        if conexao:
            conexao.close()

@app.route("/api/dividas", methods=["GET"])
def listar_dividas():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT
                    d.*,
                    c.nome AS nome_cliente,
                    COALESCE(SUM(p.valor_pago), 0) AS total_pago,
                    GREATEST(
                        d.valor_divida - COALESCE(SUM(p.valor_pago), 0),
                        0
                    ) AS saldo_restante,
                    CASE
                        WHEN GREATEST(
                            d.valor_divida - COALESCE(SUM(p.valor_pago), 0),
                            0
                        ) = 0 THEN 'Pago'
                        WHEN COALESCE(SUM(p.valor_pago), 0) > 0 THEN 'Parcial'
                        ELSE d.situacao
                    END AS situacao_calculada
                FROM Divida d
                LEFT JOIN Saída s
                    ON d.cod_saida = s.codigo_saida
                LEFT JOIN Cliente c
                    ON s.codigo_cliente = c.codigo_cliente
                LEFT JOIN Pagamento p
                    ON d.cod_divida = p.cod_divida
                    AND p.ativo = 1
                WHERE d.ativo = 1
                GROUP BY d.cod_divida, c.nome
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/api/dividas', methods=['POST'])
def cadastrar_divida():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = """
            INSERT INTO Divida (cod_saida, valor_divida, data_divida, data_vencimento, situacao) 
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            dados.get('cod_saida'), dados.get('valor_divida'), 
            dados.get('data_divida'), dados.get('data_vencimento'), dados.get('situacao')
        ))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Dívida registrada com sucesso!'}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500


@app.route("/api/dividas/<int:cod_divida>", methods=["PUT"])
def atualizar_divida(cod_divida):
    dados = request.get_json()

    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:
            # Verifica se a dívida possui pagamentos registrados
            cursor.execute("""
                SELECT COALESCE(SUM(valor_pago), 0) AS total_pago
                FROM Pagamento
                WHERE cod_divida = %s AND ativo = 1
            """, (cod_divida,))

            total_pago = float(cursor.fetchone()["total_pago"])

            # Recupera o valor e a saída atuais
            cursor.execute("""
                SELECT valor_divida, cod_saida
                FROM Divida
                WHERE cod_divida = %s AND ativo = 1
            """, (cod_divida,))

            divida_atual = cursor.fetchone()

            if not divida_atual:
                conexao.close()
                return jsonify({"erro": "Dívida não encontrada."}), 404

            if total_pago > 0 and (
                float(dados["valor_divida"]) != float(divida_atual["valor_divida"])
                or int(dados["cod_saida"]) != int(divida_atual["cod_saida"])
            ):
                conexao.close()
                return jsonify({
                    "erro": "Esta dívida possui pagamentos. Não é permitido alterar seu valor ou sua saída associada."
                }), 400

            cursor.execute("""
                UPDATE Divida
                SET valor_divida = %s,
                    data_divida = %s,
                    data_vencimento = %s,
                    situacao = %s
                WHERE cod_divida = %s AND ativo = 1
            """, (
                dados["valor_divida"],
                dados["data_divida"],
                dados["data_vencimento"],
                dados["situacao"],
                cod_divida
            ))

            conexao.commit()

        conexao.close()

        return jsonify({"mensagem": "Dívida atualizada com sucesso!"}), 200

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route("/api/dividas/<int:cod_divida>", methods=["DELETE"])
def excluir_divida(cod_divida):
    try:
        conexao = conectar_banco()

        with conexao.cursor() as cursor:

            # Verifica se existem pagamentos vinculados
            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM Pagamento
                WHERE cod_divida = %s
            """, (cod_divida,))

            resultado = cursor.fetchone()

            if resultado["total"] > 0:
                conexao.close()
                return jsonify({
                    "erro": "Não é possível excluir esta dívida porque existem pagamentos vinculados."
                }), 400

            # Inativa a dívida sem apagar o registro
            cursor.execute("""
                UPDATE Divida
                SET ativo = 0
                WHERE cod_divida = %s AND ativo = 1
            """, (cod_divida,))

            if cursor.rowcount == 0:
                conexao.close()
                return jsonify({"erro": "Dívida não encontrada."}), 404

            conexao.commit()

        conexao.close()

        return jsonify({
            "mensagem": "Dívida inativada com sucesso!"
        }), 200

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route("/api/pagamentos", methods=["GET"])
def listar_pagamentos():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            cursor.execute("SELECT * FROM Pagamento;")
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/api/pagamentos', methods=['POST'])
def cadastrar_pagamento():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = """
            INSERT INTO Pagamento (cod_divida, data_pagamento, valor_pago, forma_pagamento) 
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (
            dados.get('cod_divida'), dados.get('data_pagamento'), 
            dados.get('valor_pago'), dados.get('forma_pagamento')
        ))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Pagamento registrado com sucesso!'}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/pagamentos/<int:cod_pagamento>', methods=['PUT'])
def atualizar_pagamento(cod_pagamento):
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = """
            UPDATE Pagamento 
            SET cod_divida = %s, data_pagamento = %s, valor_pago = %s, forma_pagamento = %s 
            WHERE cod_pagamento = %s
        """
        cursor.execute(sql, (
            dados.get('cod_divida'), dados.get('data_pagamento'), 
            dados.get('valor_pago'), dados.get('forma_pagamento'), cod_pagamento
        ))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Pagamento atualizado com sucesso!'}), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

if __name__ == "__main__":
    porta = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=porta, debug=False)
