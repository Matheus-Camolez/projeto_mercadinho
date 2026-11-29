from flask import Flask, jsonify, request
from flask_cors import CORS
import pymysql
import os
from dotenv import load_dotenv
from decimal import Decimal, InvalidOperation


load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

app = Flask(__name__)
CORS(app)

def conectar_banco():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route("/", methods=["GET"])
def home():
    return jsonify({"mensagem": "API do Sistema de Controle de Estoque rodando com sucesso!"})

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

@app.route("/api/produtos", methods=["GET"])
def listar_produtos():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT p.*, c.nome_categoria 
                FROM Produto p
                LEFT JOIN Categoria c ON p.codigo_categoria = c.codigo_categoria;
            """
            cursor.execute(sql)
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/api/produtos', methods=['POST'])
def cadastrar_produto():
    dados = request.get_json()
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        sql = """
            INSERT INTO Produto 
            (nome_produto, marca, preco_venda, quantd_estoque, codigo_barras, codigo_categoria, estoque_minimo, peso_produto) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            dados.get('nome_produto'), dados.get('marca'), dados.get('preco_venda'), 
            dados.get('quantd_estoque'), dados.get('codigo_barras'), dados.get('codigo_categoria'), 
            dados.get('estoque_minimo'), dados.get('peso_produto')
        ))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Produto cadastrado com sucesso!'}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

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
        sql = """
            INSERT INTO Item_Entrada (cod_entrada, cod_produto, quantd_recebida, preco_compra) 
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (
            dados.get('cod_entrada'), dados.get('cod_produto'), 
            dados.get('quantd_recebida'), dados.get('preco_compra')
        ))
        conexao.commit()
        cursor.close()
        conexao.close()
        return jsonify({'mensagem': 'Item de entrada registrado com sucesso!'}), 201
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
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            cursor.execute("SELECT * FROM Cliente;")
            dados = cursor.fetchall()
        conexao.close()
        return jsonify(dados), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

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

@app.route("/api/dividas", methods=["GET"])
def listar_dividas():
    try:
        conexao = conectar_banco()
        with conexao.cursor() as cursor:
            sql = """
                SELECT d.*, c.nome as nome_cliente 
                FROM Divida d
                LEFT JOIN Saída s ON d.cod_saida = s.codigo_saida
                LEFT JOIN Cliente c ON s.código_cliente = c.codigo_cliente;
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
    app.run(debug=True, port=porta)
