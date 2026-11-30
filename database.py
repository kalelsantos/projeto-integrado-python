import sqlite3

def conectar():
    return sqlite3.connect("maonamassa.db", check_same_thread=False)

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            forma_pagamento TEXT NOT NULL,
            valor_total REAL NOT NULL,
            status TEXT NOT NULL,
            status_pagamento TEXT DEFAULT 'Pendente',
            tempo_prep INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entregadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            veiculo TEXT NOT NULL,
            telefone TEXT NOT NULL,
            status TEXT DEFAULT 'Disponível',
            entregas INTEGER DEFAULT 0,
            avaliacao REAL DEFAULT 5.0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entregas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            motoboy TEXT NOT NULL,
            endereco TEXT NOT NULL,
            valor_entrega REAL NOT NULL,
            tempo_estimado INTEGER NOT NULL,
            status TEXT DEFAULT 'Em Rota'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS financeiro (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            valor REAL NOT NULL,
            descricao TEXT
        )
    """)

    conn.commit()
    conn.close()

def inserir_pedido (cliente, forma_pagamento, valor_total, status, status_pagamento, tempo_prep):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO pedidos (cliente, forma_pagamento, valor_total, status, status_pagamento, tempo_prep)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (cliente, forma_pagamento, valor_total, status, status_pagamento, tempo_prep))

    cursor.execute("""
        INSERT INTO financeiro (tipo, valor, descricao)
        VALUES ('Valor dos Pedidos', ?, ?)
    """, (valor_total, f"Pedido de {cliente}"))

    conn.commit()
    conn.close()

def listar_pedidos():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, cliente, forma_pagamento, valor_total, status, status_pagamento, tempo_prep FROM pedidos ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados

def inserir_entregador(nome, veiculo, telefone, status):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO entregadores (nome, veiculo, telefone, status)
        VALUES (?, ?, ?, ?)
    """, (nome, veiculo, telefone, status))

    conn.commit()
    conn.close()

def listar_entregadores():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, veiculo, telefone, status, entregas, avaliacao FROM entregadores ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados

def inserir_entrega(pedido_id, motoboy, endereco, valor_entrega, tempo_estimado, status="Aguardando Retirada"):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO entregas (pedido_id, motoboy, endereco, valor_entrega, tempo_estimado, status)
        VALUES (?, ?, ?, ?, ?, ?)

    """, (pedido_id, motoboy, endereco, valor_entrega, tempo_estimado, status))

    cursor.execute("""
        INSERT INTO financeiro (tipo, valor, descricao)
        VALUES ('Taxa de Entrega', ?, ?)
        """, (valor_entrega, f"Entrega do Pedido #{pedido_id}"))
    
    cursor.execute("""
        UPDATE entregadores SET status = 'Em Rota' WHERE nome = ?
        """, (motoboy,))
    
    cursor.execute("""
        UPDATE pedidos SET status = 'Concluído' WHERE id = ?
    """, (pedido_id,))

    conn.commit()
    conn.close()


def listar_entregas():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, pedido_id, motoboy, endereco, valor_entrega, tempo_estimado, status FROM entregas ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados

def inserir_movimentacao(tipo, valor, descricao):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO financeiro(tipo, valor, descricao)
        VALUES (?, ?, ?)""", (tipo, valor, descricao))
    
    conn.commit()
    conn.close()

def listar_financeiro():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, tipo, valor, descricao FROM financeiro ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados

def atualizar_pedido(id_pedido, novo_status, novo_pagamento):
    conn = sqlite3.connect("maonamassa.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE pedidos SET status = ?, status_pagamento = ? WHERE id = ?",
        (novo_status, novo_pagamento, id_pedido)
    )
    conn.commit()
    conn.close()

def atualizar_status_entregador(id_entregador, novo_status):
    conn = sqlite3.connect("maonamassa.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE entregadores SET status = ? WHERE id = ?",
        (novo_status, id_entregador)
    )
    conn.commit()
    conn.close()

def avaliar_entregador(id_entregador, nova_nota):
    conn = sqlite3.connect("maonamassa.db")
    cursor = conn.cursor()
    cursor.execute("SELECT avaliacao, qtd_avaliacoes FROM entregadores WHERE id = ?", (id_entregador,))
    resultado = cursor.fetchone()
    if resultado:
        media_atual, qtd_atual = resultado
        nova_qtd = qtd_atual + 1
        nova_media = nova_nota if qtd_atual == 0 else ((media_atual * qtd_atual) + nova_nota) / nova_qtd
        cursor.execute(
            "UPDATE entregadores SET avaliacao = ?, qtd_avaliacoes = ? WHERE id = ?",
            (round(nova_media, 1), nova_qtd, id_entregador)
        )
    conn.commit()
    conn.close()

def atualizar_entrega(id_entrega, novo_status, novo_tempo):
    conn = sqlite3.connect("maonamassa.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE entregas SET status = ?, tempo_estimado = ? WHERE id = ?",
        (novo_status, novo_tempo, id_entrega)
    )
    conn.commit()
    conn.close()