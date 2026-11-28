"""Camada de acesso a dados e inicialização do banco SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from pricing import calcular_custo_produto, calcular_simulacao

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / "schema.sql"
DEFAULT_DB_PATH = BASE_DIR / "calc3d.db"


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Abre conexão SQLite com suporte a Row dict e chaves estrangeiras habilitadas."""
    target = Path(db_path) if db_path else DEFAULT_DB_PATH
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str | Path | None = None) -> None:
    """Cria as tabelas a partir de schema.sql e popula dados iniciais caso o banco esteja vazio."""
    conn = get_connection(db_path)
    try:
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        has_params = conn.execute("SELECT COUNT(*) FROM parametros_custo").fetchone()[0]
        if has_params == 0:
            _seed_data(conn)
        conn.commit()
    finally:
        conn.close()


def _seed_data(conn: sqlite3.Connection) -> None:
    """Popula parâmetros, categorias, produtos da planilha do estudo de caso e simulações iniciais."""
    conn.execute(
        """
        INSERT INTO parametros_custo (
            valor_impressora, vida_util_horas, custo_kwh, potencia_watts,
            custo_filamento_kg, custo_embalagem, taxa_marketplace_pct, multiplicador_sugestao
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (3500.00, 10000.0, 0.90, 150.0, 100.00, 0.50, 20.0, 3.0),
    )
    param_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    params = dict(
        conn.execute("SELECT * FROM parametros_custo WHERE id = ?", (param_id,)).fetchone()
    )

    categorias = [
        ("Acessórios", "Acessórios de moda, cosplay e uso pessoal impressos em 3D."),
        ("Decoração", "Peças decorativas e ornamentos para ambientes internos."),
        ("Colecionáveis", "Miniaturas, cartas e itens temáticos colecionáveis."),
        ("Suportes", "Suportes organizadores para controles, fones e dispositivos."),
        ("Utilidades", "Peças funcionais, cortadores e componentes para uso doméstico."),
    ]
    conn.executemany(
        "INSERT INTO categorias (nome, descricao) VALUES (?, ?)",
        categorias,
    )

    cat_map = {
        row["nome"]: row["id"]
        for row in conn.execute("SELECT id, nome FROM categorias").fetchall()
    }

    # 15 produtos reais extraídos do estudo de caso (Vendas.xlsx), incluindo 3 itens
    # cujo preço praticado fica abaixo do ponto de equilíbrio ao contabilizar depreciação + taxa de 20%.
    produtos_seed = [
        ("4 Orelhas Coelho", "Acessórios", 86.0, 4.0, "Kit com 4 orelhas decorativas para headset.", 11.00),
        ("Boia do Filtro Aquário", "Utilidades", 3.0, 0.35, "Peça de reposição leve para filtro de aquário.", 4.50),
        ("Brinco Gato Fantasma", "Acessórios", 8.0, 0.40, "Par de brincos temáticos em PLA.", 6.90),
        ("Cantoneira Barroco", "Decoração", 78.0, 8.0, "Cantoneira ornamental estilo barroco.", 13.00),
        ("Carta Rayquaza", "Colecionáveis", 85.0, 6.0, "Placa colecionável em relevo inspirada em Pokémon.", 24.90),
        ("Carta Sprigatito", "Colecionáveis", 18.0, 1.30, "Carta decorativa em relevo 3D.", 12.50),
        ("Chifre Headphone", "Acessórios", 20.0, 1.0, "Par de acessórios removíveis para fone de ouvido.", 11.90),
        ("Cortador Kit 5", "Utilidades", 92.0, 3.60, "Conjunto com 5 cortadores para confeitaria.", 30.50),
        ("Dedo que Aponta", "Decoração", 40.0, 3.40, "Objeto decorativo articulado para mesa.", 14.90),
        ("Groot Suporte Controle", "Suportes", 200.0, 5.70, "Suporte temático reforçado para controle de console.", 63.80),
        ("Pavão Barroco", "Decoração", 57.0, 9.15, "Aplique decorativo detalhado de alta duração.", 12.50),
        ("Pokémon Casco Bulba 10cm", "Colecionáveis", 26.6, 1.40, "Miniatura temática de 10 cm para decoração.", 13.50),
        ("Suporte Controle Coração", "Suportes", 60.0, 1.40, "Base dupla para controles com tema coração.", 22.90),
        ("Suporte Cubone", "Suportes", 67.0, 2.30, "Suporte colecionável para joystick.", 24.50),
        ("Yoda Baby", "Colecionáveis", 56.29, 4.40, "Miniatura decorativa detalhada de 10 cm.", 22.00),
    ]

    for nome, cat_nome, peso, tempo, desc, preco in produtos_seed:
        conn.execute(
            """
            INSERT INTO produtos (
                categoria_id, nome, peso_gramas, tempo_impressao_horas, descricao, preco_venda_atual
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (cat_map[cat_nome], nome, peso, tempo, desc, preco),
        )

    # 3 simulações iniciais registradas no histórico
    produtos_map = {
        row["nome"]: dict(row)
        for row in conn.execute("SELECT * FROM produtos").fetchall()
    }
    simulacoes_seed = [
        ("Groot Suporte Controle", 63.80),
        ("4 Orelhas Coelho", 25.00),
        ("Cantoneira Barroco", 28.00),
    ]
    for prod_nome, preco_sim in simulacoes_seed:
        prod = produtos_map[prod_nome]
        custos = calcular_custo_produto(prod["peso_gramas"], prod["tempo_impressao_horas"], params)
        sim = calcular_simulacao(custos["custo_total"], preco_sim, params["taxa_marketplace_pct"])
        conn.execute(
            """
            INSERT INTO simulacoes (
                produto_id, parametro_id, preco_venda_simulado,
                custo_filamento, custo_energia, custo_depreciacao, custo_embalagem, custo_total,
                taxa_marketplace_valor, valor_liquido, lucro_estimado, margem_lucro_pct
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prod["id"],
                param_id,
                preco_sim,
                custos["custo_filamento"],
                custos["custo_energia"],
                custos["custo_depreciacao"],
                custos["custo_embalagem"],
                custos["custo_total"],
                sim["taxa_marketplace_valor"],
                sim["valor_liquido"],
                sim["lucro_estimado"],
                sim["margem_lucro_pct"],
            ),
        )


def get_active_params(conn: sqlite3.Connection) -> dict[str, Any]:
    """Retorna o registro ativo de parâmetros de custo."""
    row = conn.execute("SELECT * FROM parametros_custo ORDER BY id DESC LIMIT 1").fetchone()
    return dict(row) if row else {}


def enrich_produto(row: sqlite3.Row | dict[str, Any], params: dict[str, Any]) -> dict[str, Any]:
    """Combina dados do produto com os cálculos atualizados de custo, taxa e rentabilidade."""
    item = dict(row)
    custos = calcular_custo_produto(
        float(item["peso_gramas"]),
        float(item["tempo_impressao_horas"]),
        params,
    )
    sim = calcular_simulacao(
        custos["custo_total"],
        float(item["preco_venda_atual"]),
        float(params["taxa_marketplace_pct"]),
    )
    item.update(custos)
    item["taxa_marketplace_valor"] = sim["taxa_marketplace_valor"]
    item["valor_liquido"] = sim["valor_liquido"]
    item["lucro_estimado"] = sim["lucro_estimado"]
    item["margem_lucro_pct"] = sim["margem_lucro_pct"]
    item["lucrativo"] = sim["lucro_estimado"] >= 0
    return item
