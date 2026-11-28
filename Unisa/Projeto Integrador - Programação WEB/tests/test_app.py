"""Suíte de testes automatizados para lógica de cálculo, banco SQLite e API REST."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app  # noqa: E402
from pricing import (  # noqa: E402
    ValidationError,
    calcular_custo_produto,
    calcular_simulacao,
    calcular_taxas_horarias,
    validar_parametros,
)


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_calc3d.db"
    flask_app = create_app(db_path=db_file)
    flask_app.config.update({"TESTING": True})
    with flask_app.test_client() as test_client:
        yield test_client


# ----------------------------------------------------------------------
# Testes unitários do módulo de domínio (pricing.py)
# ----------------------------------------------------------------------


def test_calcular_taxas_horarias():
    params = {
        "valor_impressora": 3500.00,
        "vida_util_horas": 10000.0,
        "custo_kwh": 0.90,
        "potencia_watts": 150.0,
        "custo_filamento_kg": 100.00,
    }
    taxas = calcular_taxas_horarias(params)
    assert taxas["custo_grama"] == 0.10
    assert taxas["custo_hora_energia"] == 0.135
    assert taxas["custo_hora_depreciacao"] == 0.35


def test_calcular_custo_produto_com_depreciacao():
    params = {
        "valor_impressora": 3500.00,
        "vida_util_horas": 10000.0,
        "custo_kwh": 0.90,
        "potencia_watts": 150.0,
        "custo_filamento_kg": 100.00,
        "custo_embalagem": 0.50,
        "multiplicador_sugestao": 3.0,
    }
    custos = calcular_custo_produto(86.0, 4.0, params)
    assert custos["custo_filamento"] == 8.60
    assert custos["custo_energia"] == 0.54
    assert custos["custo_depreciacao"] == 1.40
    assert custos["custo_embalagem"] == 0.50
    assert custos["custo_total"] == 11.04
    assert custos["preco_sugerido"] == 33.12


def test_calcular_simulacao_lucro_e_prejuizo():
    sim_lucro = calcular_simulacao(custo_total=11.04, preco_venda=25.00, taxa_marketplace_pct=20.0)
    assert sim_lucro["taxa_marketplace_valor"] == 5.00
    assert sim_lucro["valor_liquido"] == 20.00
    assert sim_lucro["lucro_estimado"] == 8.96
    assert sim_lucro["margem_lucro_pct"] == 35.84

    sim_prejuizo = calcular_simulacao(custo_total=11.04, preco_venda=11.00, taxa_marketplace_pct=20.0)
    assert sim_prejuizo["taxa_marketplace_valor"] == 2.20
    assert sim_prejuizo["valor_liquido"] == 8.80
    assert sim_prejuizo["lucro_estimado"] == -2.24
    assert sim_prejuizo["margem_lucro_pct"] < 0


def test_validacao_parametros_invalidos():
    with pytest.raises(ValidationError):
        validar_parametros(
            {
                "valor_impressora": 2000,
                "vida_util_horas": 0,
                "custo_kwh": 0.9,
                "potencia_watts": 150,
                "custo_filamento_kg": 100,
                "custo_embalagem": 0.5,
                "taxa_marketplace_pct": 20,
            }
        )
    with pytest.raises(ValidationError):
        validar_parametros(
            {
                "valor_impressora": 2000,
                "vida_util_horas": 5000,
                "custo_kwh": 0.9,
                "potencia_watts": 150,
                "custo_filamento_kg": 100,
                "custo_embalagem": 0.5,
                "taxa_marketplace_pct": 105,
            }
        )


# ----------------------------------------------------------------------
# Testes de integração HTTP + Banco Relacional SQLite
# ----------------------------------------------------------------------


def test_paginas_html_retornam_200(client):
    for rota in ["/", "/parametros", "/produtos", "/simulacoes", "/relatorios"]:
        resp = client.get(rota)
        assert resp.status_code == 200


def test_dashboard_seed_e_indicadores(client):
    resp = client.get("/api/dashboard")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["total_produtos"] == 15
    assert data["produtos_lucrativos"] == 12
    assert data["produtos_prejuizo"] == 3
    assert len(data["top_lucrativos"]) == 5
    assert len(data["alertas_prejuizo"]) == 3


def test_crud_completo_produto(client):
    cats = client.get("/api/categorias").get_json()["categorias"]
    cat_id = cats[0]["id"]

    # Create
    create_resp = client.post(
        "/api/produtos",
        json={
            "nome": "Suporte Teste Headset",
            "categoria_id": cat_id,
            "peso_gramas": 50,
            "tempo_impressao_horas": 2.0,
            "preco_venda_atual": 25.00,
            "descricao": "Peça de teste automatizado",
        },
    )
    assert create_resp.status_code == 201
    prod = create_resp.get_json()["produto"]
    prod_id = prod["id"]
    # 5.00 filamento + 0.27 energia + 0.70 depreciacao + 0.50 embalagem = 6.47
    assert prod["custo_total"] == 6.47

    # Update
    upd_resp = client.put(
        f"/api/produtos/{prod_id}",
        json={
            "nome": "Suporte Teste Atualizado",
            "categoria_id": cat_id,
            "peso_gramas": 60,
            "tempo_impressao_horas": 2.0,
            "preco_venda_atual": 30.00,
            "descricao": "Editado",
        },
    )
    assert upd_resp.status_code == 200
    assert upd_resp.get_json()["produto"]["nome"] == "Suporte Teste Atualizado"

    # Delete
    del_resp = client.delete(f"/api/produtos/{prod_id}")
    assert del_resp.status_code == 200
    assert client.delete(f"/api/produtos/{prod_id}").status_code == 404


def test_atualizar_parametros_recalcula_produtos(client):
    resp = client.put(
        "/api/parametros",
        json={
            "valor_impressora": 4000.00,
            "vida_util_horas": 8000.0,
            "custo_kwh": 1.00,
            "potencia_watts": 200.0,
            "custo_filamento_kg": 120.00,
            "custo_embalagem": 1.00,
            "taxa_marketplace_pct": 18.0,
            "multiplicador_sugestao": 3.0,
        },
    )
    assert resp.status_code == 200
    taxas = resp.get_json()["taxas"]
    assert taxas["custo_hora_depreciacao"] == 0.50

    prev = client.post(
        "/api/calcular-custo",
        json={"peso_gramas": 100, "tempo_impressao_horas": 2.0},
    ).get_json()
    # 12.00 filamento + 0.40 energia + 1.00 depreciacao + 1.00 embalagem = 14.40
    assert prev["custo_total"] == 14.40


def test_simulacoes_criar_aplicar_e_excluir(client):
    prods = client.get("/api/produtos").get_json()["produtos"]
    alvo = prods[0]

    sim_resp = client.post(
        "/api/simulacoes",
        json={"produto_id": alvo["id"], "preco_venda_simulado": 42.50, "salvar": True},
    )
    assert sim_resp.status_code == 201
    sim_id = sim_resp.get_json()["simulacao"]["id"]

    aplicar_resp = client.post(f"/api/simulacoes/{sim_id}/aplicar")
    assert aplicar_resp.status_code == 200

    prods_after = client.get("/api/produtos").get_json()["produtos"]
    atualizado = next(p for p in prods_after if p["id"] == alvo["id"])
    assert atualizado["preco_venda_atual"] == 42.50

    del_resp = client.delete(f"/api/simulacoes/{sim_id}")
    assert del_resp.status_code == 200


def test_relatorio_filtros_e_exportacao_csv(client):
    prejuizo_resp = client.get("/api/relatorio?situacao=prejuizo&ordenar=lucro_asc")
    assert prejuizo_resp.status_code == 200
    data = prejuizo_resp.get_json()
    assert data["resumo"]["total_produtos"] == 3
    assert all(item["lucro_estimado"] < 0 for item in data["itens"])

    busca_resp = client.get("/api/relatorio?busca=Groot")
    assert busca_resp.status_code == 200
    assert len(busca_resp.get_json()["itens"]) == 1

    csv_resp = client.get("/api/relatorio/csv")
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.content_type
    assert "Groot Suporte Controle" in csv_resp.data.decode("utf-8")
