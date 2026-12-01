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
            avaliacao REAL DEFAULT 5.0,
            qtd_avaliacoes INTEGER DEFAULT 0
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
            status TEXT DEFAULT 'Aguardando Retirada'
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


def inserir_pedido(cliente, forma_pagamento, valor_total, status, tempo_prep, status_pagamento="Pendente"):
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
    cursor.execute("SELECT id, cliente, valor_total, status, status_pagamento, tempo_prep FROM pedidos ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados

    
def atualizar_pedido(id_pedido, novo_status, novo_pagamento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT valor_total FROM pedidos WHERE id = ?", (id_pedido,))
    resultado = cursor.fetchone()
    if resultado:
        valor_total = resultado[0]
        cursor.execute(
            "UPDATE pedidos SET status = ?, status_pagamento = ? WHERE id = ?",
            (novo_status, novo_pagamento, id_pedido)
        )

        cursor.execute(
            "DELETE FROM financeiro WHERE descricao IN (?, ?)",
            (f"Pagamento Pedido #{id_pedido}", f"Reembolso Pedido #{id_pedido}")
        )

        if novo_pagamento == "Pago":
            cursor.execute(
                "INSERT INTO financeiro (tipo, valor, descricao) VALUES ('Pagamentos Realizados', ?, ?)",
                (valor_total, f"Pagamento Pedido #{id_pedido}")
            )
        elif novo_pagamento == "Reembolsado":
            cursor.execute(
                "INSERT INTO financeiro (tipo, valor, descricao) VALUES ('Reembolsos', ?, ?)",
                (valor_total, f"Reembolso Pedido #{id_pedido}")
            )

    conn.commit()
    conn.close()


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

    
def atualizar_status_entregador(nome_entregador, novo_status):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE entregadores SET status = ? WHERE nome = ?",
        (novo_status, nome_entregador)
    )
    conn.commit()
    conn.close()

def avaliar_entregador(nome_entregador, nova_nota):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT avaliacao, qtd_avaliacoes FROM entregadores WHERE nome = ?", (nome_entregador,))
    resultado = cursor.fetchone()
    if resultado:
        media_atual, qtd_atual = resultado
        nova_qtd = qtd_atual + 1
        nova_media = nova_nota if qtd_atual == 0 else ((media_atual * qtd_atual) + nova_nota) / nova_qtd
        cursor.execute(
            "UPDATE entregadores SET avaliacao = ?, qtd_avaliacoes = ? WHERE nome = ?",
            (round(nova_media, 1), nova_qtd, nome_entregador)
        )
    conn.commit()
    conn.close()

    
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

    
def atualizar_entrega(id_entrega, novo_status, novo_tempo):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT motoboy, status FROM entregas WHERE id = ?", (id_entrega,))
    resultado = cursor.fetchone()
    if resultado:
        motoboy, status_anterior = resultado
        cursor.execute(
            "UPDATE entregas SET status = ?, tempo_estimado = ? WHERE id = ?",
            (novo_status, novo_tempo, id_entrega)
        )
        if novo_status == "Entregue" and status_anterior != "Entregue":
            cursor.execute(
                "UPDATE entregadores SET status = 'Disponível', entregas = entregas + 1 WHERE nome = ?",
                (motoboy,)
            )
        elif novo_status == "Cancelada" and status_anterior != "Cancelada":
            cursor.execute(
                "UPDATE entregadores SET status = 'Disponível' WHERE nome = ?",
                (motoboy,)
            )
        elif novo_status == "Em Rota" and status_anterior != "Em Rota":
            cursor.execute(
                "UPDATE entregadores SET status = 'Em Rota' WHERE nome = ?",
                (motoboy,)
            )
    conn.commit()
    conn.close()


def inserir_movimentacao(tipo, valor, descricao):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO financeiro (tipo, valor, descricao)
        VALUES (?, ?, ?)
    """, (tipo, valor, descricao))

    conn.commit()
    conn.close()


def listar_financeiro():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, tipo, valor, descricao FROM financeiro ORDER BY id DESC")
    dados = cursor.fetchall()
    conn.close()
    return dados
    
def popular_dados_exemplo():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM pedidos")
    ja_tem_dados = cursor.fetchone()[0] > 0
    conn.close()

    if ja_tem_dados:
        return

    inserir_entregador("Carlos Silva", "Motocicleta", "(11) 98765-4321", "Disponível")
    inserir_entregador("Mariana Costa", "Motocicleta", "(11) 97654-3210", "Disponível")
    inserir_entregador("João Pedro", "Bicicleta", "(11) 96543-2109", "Disponível")
    inserir_entregador("Rafael Lima", "Carro", "(11) 95432-1098", "Indisponível")

    inserir_pedido("Letícia Vitorino", "Cartão de Crédito", 120.00, "Recebido", 40)
    inserir_pedido("Ana Paula", "Pix", 85.00, "Recebido", 30)
    inserir_pedido("Fernanda Souza", "Pix", 64.50, "Recebido", 25)
    inserir_pedido("Lucas Mendes", "Dinheiro", 48.00, "Preparando", 20)
    inserir_pedido("Juliana Rocha", "Cartão de Débito", 92.00, "Recebido", 35)
    inserir_pedido("Marcos Vinícius", "Pix", 55.00, "Cancelado", 30)
    inserir_pedido("Marcel Teixeira", "Dinheiro", 66.60, "Preparando", 20)
    inserir_pedido("Fernando Leonid", "Cartão de Débito", 42.00, "Recebido", 35)
    inserir_pedido("João Meyer", "Pix", 192.16, "Recebido", 30)

    ids_ped = [p[0] for p in reversed(listar_pedidos())]

    inserir_entrega(ids_ped[0], "Carlos Silva", "Rua das Flores, 120 - Centro", 10.00, 20)
    inserir_entrega(ids_ped[1], "Mariana Costa", "Av. Paulista, 1500 - Bela Vista", 12.00, 25)
    inserir_entrega(ids_ped[2], "João Pedro", "Rua Augusta, 450 - Consolação", 8.00, 15)

    ids_ent = [e[0] for e in reversed(listar_entregas())]

    atualizar_entrega(ids_ent[0], "Entregue", 18)
    atualizar_entrega(ids_ent[1], "Entregue", 22)
    atualizar_entrega(ids_ent[2], "Em Rota", 15)

    atualizar_pedido(ids_ped[0], "Concluído", "Pago")
    atualizar_pedido(ids_ped[1], "Concluído", "Pago")
    atualizar_pedido(ids_ped[2], "Concluído", "Pago")
    atualizar_pedido(ids_ped[5], "Cancelado", "Reembolsado")

    avaliar_entregador("Carlos Silva", 5.0)
    avaliar_entregador("Mariana Costa", 4.5)
    avaliar_entregador("João Pedro", 4.8)