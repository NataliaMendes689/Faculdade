"""Aplicação Flask principal do Sistema Web para Cálculo de Custo e Lucro em Impressão 3D."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, render_template, request

from database import DEFAULT_DB_PATH, enrich_produto, get_active_params, get_connection, init_db
from pricing import (
    ValidationError,
    calcular_custo_produto,
    calcular_simulacao,
    calcular_taxas_horarias,
    validar_parametros,
    validar_produto,
)


def create_app(db_path: str | Path | None = None) -> Flask:
    """Factory da aplicação Flask com suporte a caminho configurável de banco SQLite."""
    app = Flask(__name__)
    target_db = Path(db_path) if db_path else DEFAULT_DB_PATH
    app.config["DB_PATH"] = str(target_db)
    init_db(target_db)

    def db_conn():
        return get_connection(app.config["DB_PATH"])

    # ------------------------------------------------------------------
    # Rotas de páginas HTML (Jinja2)
    # ------------------------------------------------------------------

    @app.get("/")
    def page_dashboard():
        return render_template("dashboard.html", active_page="dashboard")

    @app.get("/parametros")
    def page_parametros():
        return render_template("parametros.html", active_page="parametros")

    @app.get("/produtos")
    def page_produtos():
        return render_template("produtos.html", active_page="produtos")

    @app.get("/simulacoes")
    def page_simulacoes():
        return render_template("simulacoes.html", active_page="simulacoes")

    @app.get("/relatorios")
    def page_relatorios():
        return render_template("relatorios.html", active_page="relatorios")

    # ------------------------------------------------------------------
    # Rotas da API REST (JSON)
    # ------------------------------------------------------------------

    @app.get("/api/dashboard")
    def api_dashboard():
        conn = db_conn()
        try:
            params = get_active_params(conn)
            rows = conn.execute(
                """
                SELECT p.*, c.nome AS categoria_nome
                FROM produtos p
                JOIN categorias c ON c.id = p.categoria_id
                ORDER BY p.nome COLLATE NOCASE ASC
                """
            ).fetchall()
            produtos = [enrich_produto(r, params) for r in rows]
            total = len(produtos)
            lucrativos = sum(1 for p in produtos if p["lucro_estimado"] >= 0)
            prejuizo = total - lucrativos
            lucro_total = round(sum(p["lucro_estimado"] for p in produtos), 2)
            lucro_medio = round(lucro_total / total, 2) if total > 0 else 0.0

            top_lucrativos = sorted(produtos, key=lambda x: x["lucro_estimado"], reverse=True)[:5]
            alertas_prejuizo = sorted(
                [p for p in produtos if p["lucro_estimado"] < 0],
                key=lambda x: x["lucro_estimado"],
            )

            return jsonify(
                {
                    "total_produtos": total,
                    "produtos_lucrativos": lucrativos,
                    "produtos_prejuizo": prejuizo,
                    "lucro_total_estimado": lucro_total,
                    "lucro_medio": lucro_medio,
                    "top_lucrativos": top_lucrativos,
                    "alertas_prejuizo": alertas_prejuizo,
                }
            )
        finally:
            conn.close()

    @app.get("/api/parametros")
    def api_get_parametros():
        conn = db_conn()
        try:
            params = get_active_params(conn)
            taxas = calcular_taxas_horarias(params)
            return jsonify({"parametros": params, "taxas": taxas})
        finally:
            conn.close()

    @app.put("/api/parametros")
    def api_update_parametros():
        payload = request.get_json(silent=True) or {}
        try:
            clean = validar_parametros(payload)
        except ValidationError as exc:
            return jsonify({"erro": str(exc)}), 400

        conn = db_conn()
        try:
            current = get_active_params(conn)
            conn.execute(
                """
                UPDATE parametros_custo
                SET valor_impressora = ?,
                    vida_util_horas = ?,
                    custo_kwh = ?,
                    potencia_watts = ?,
                    custo_filamento_kg = ?,
                    custo_embalagem = ?,
                    taxa_marketplace_pct = ?,
                    multiplicador_sugestao = ?,
                    atualizado_em = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (
                    clean["valor_impressora"],
                    clean["vida_util_horas"],
                    clean["custo_kwh"],
                    clean["potencia_watts"],
                    clean["custo_filamento_kg"],
                    clean["custo_embalagem"],
                    clean["taxa_marketplace_pct"],
                    clean["multiplicador_sugestao"],
                    current["id"],
                ),
            )
            conn.commit()
            updated = get_active_params(conn)
            taxas = calcular_taxas_horarias(updated)
            return jsonify(
                {
                    "mensagem": "Parâmetros de custo atualizados com sucesso.",
                    "parametros": updated,
                    "taxas": taxas,
                }
            )
        finally:
            conn.close()

    @app.get("/api/categorias")
    def api_list_categorias():
        conn = db_conn()
        try:
            rows = conn.execute("SELECT * FROM categorias ORDER BY nome COLLATE NOCASE ASC").fetchall()
            return jsonify({"categorias": [dict(r) for r in rows]})
        finally:
            conn.close()

    @app.post("/api/categorias")
    def api_create_categoria():
        payload = request.get_json(silent=True) or {}
        nome = str(payload.get("nome", "")).strip()
        descricao = str(payload.get("descricao", "")).strip()
        if not nome:
            return jsonify({"erro": "O nome da categoria é obrigatório."}), 400

        conn = db_conn()
        try:
            exists = conn.execute(
                "SELECT id FROM categorias WHERE lower(nome) = lower(?)", (nome,)
            ).fetchone()
            if exists:
                return jsonify({"erro": "Já existe uma categoria com esse nome."}), 400
            cur = conn.execute(
                "INSERT INTO categorias (nome, descricao) VALUES (?, ?)",
                (nome, descricao),
            )
            conn.commit()
            cat = conn.execute("SELECT * FROM categorias WHERE id = ?", (cur.lastrowid,)).fetchone()
            return jsonify({"mensagem": "Categoria criada com sucesso.", "categoria": dict(cat)}), 201
        finally:
            conn.close()

    @app.get("/api/produtos")
    def api_list_produtos():
        conn = db_conn()
        try:
            params = get_active_params(conn)
            rows = conn.execute(
                """
                SELECT p.*, c.nome AS categoria_nome
                FROM produtos p
                JOIN categorias c ON c.id = p.categoria_id
                ORDER BY p.id DESC
                """
            ).fetchall()
            return jsonify({"produtos": [enrich_produto(r, params) for r in rows]})
        finally:
            conn.close()

    @app.post("/api/produtos")
    def api_create_produto():
        payload = request.get_json(silent=True) or {}
        try:
            clean = validar_produto(payload)
        except ValidationError as exc:
            return jsonify({"erro": str(exc)}), 400

        conn = db_conn()
        try:
            cat = conn.execute("SELECT id FROM categorias WHERE id = ?", (clean["categoria_id"],)).fetchone()
            if not cat:
                return jsonify({"erro": "Categoria não encontrada."}), 404

            cur = conn.execute(
                """
                INSERT INTO produtos (
                    categoria_id, nome, peso_gramas, tempo_impressao_horas, descricao, preco_venda_atual
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    clean["categoria_id"],
                    clean["nome"],
                    clean["peso_gramas"],
                    clean["tempo_impressao_horas"],
                    clean["descricao"],
                    clean["preco_venda_atual"],
                ),
            )
            conn.commit()
            params = get_active_params(conn)
            row = conn.execute(
                """
                SELECT p.*, c.nome AS categoria_nome
                FROM produtos p
                JOIN categorias c ON c.id = p.categoria_id
                WHERE p.id = ?
                """,
                (cur.lastrowid,),
            ).fetchone()
            return jsonify(
                {
                    "mensagem": "Produto cadastrado com sucesso.",
                    "produto": enrich_produto(row, params),
                }
            ), 201
        finally:
            conn.close()

    @app.put("/api/produtos/<int:produto_id>")
    def api_update_produto(produto_id: int):
        payload = request.get_json(silent=True) or {}
        try:
            clean = validar_produto(payload)
        except ValidationError as exc:
            return jsonify({"erro": str(exc)}), 400

        conn = db_conn()
        try:
            existing = conn.execute("SELECT id FROM produtos WHERE id = ?", (produto_id,)).fetchone()
            if not existing:
                return jsonify({"erro": "Produto não encontrado."}), 404
            cat = conn.execute("SELECT id FROM categorias WHERE id = ?", (clean["categoria_id"],)).fetchone()
            if not cat:
                return jsonify({"erro": "Categoria não encontrada."}), 404

            conn.execute(
                """
                UPDATE produtos
                SET categoria_id = ?,
                    nome = ?,
                    peso_gramas = ?,
                    tempo_impressao_horas = ?,
                    descricao = ?,
                    preco_venda_atual = ?,
                    atualizado_em = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (
                    clean["categoria_id"],
                    clean["nome"],
                    clean["peso_gramas"],
                    clean["tempo_impressao_horas"],
                    clean["descricao"],
                    clean["preco_venda_atual"],
                    produto_id,
                ),
            )
            conn.commit()
            params = get_active_params(conn)
            row = conn.execute(
                """
                SELECT p.*, c.nome AS categoria_nome
                FROM produtos p
                JOIN categorias c ON c.id = p.categoria_id
                WHERE p.id = ?
                """,
                (produto_id,),
            ).fetchone()
            return jsonify(
                {
                    "mensagem": "Produto atualizado com sucesso.",
                    "produto": enrich_produto(row, params),
                }
            )
        finally:
            conn.close()

    @app.delete("/api/produtos/<int:produto_id>")
    def api_delete_produto(produto_id: int):
        conn = db_conn()
        try:
            existing = conn.execute("SELECT id FROM produtos WHERE id = ?", (produto_id,)).fetchone()
            if not existing:
                return jsonify({"erro": "Produto não encontrado."}), 404
            conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
            conn.commit()
            return jsonify({"mensagem": "Produto excluído com sucesso."})
        finally:
            conn.close()

    @app.post("/api/calcular-custo")
    def api_calcular_custo():
        payload = request.get_json(silent=True) or {}
        try:
            peso = float(payload.get("peso_gramas", 0))
            tempo = float(payload.get("tempo_impressao_horas", 0))
        except (TypeError, ValueError):
            return jsonify({"erro": "Peso e tempo devem ser numéricos."}), 400

        conn = db_conn()
        try:
            params = get_active_params(conn)
            try:
                custos = calcular_custo_produto(peso, tempo, params)
            except ValidationError as exc:
                return jsonify({"erro": str(exc)}), 400
            return jsonify(custos)
        finally:
            conn.close()

    @app.get("/api/simulacoes")
    def api_list_simulacoes():
        conn = db_conn()
        try:
            rows = conn.execute(
                """
                SELECT s.*, p.nome AS produto_nome, c.nome AS categoria_nome
                FROM simulacoes s
                JOIN produtos p ON p.id = s.produto_id
                JOIN categorias c ON c.id = p.categoria_id
                ORDER BY s.id DESC
                """
            ).fetchall()
            return jsonify({"simulacoes": [dict(r) for r in rows]})
        finally:
            conn.close()

    @app.post("/api/simulacoes")
    def api_create_simulacao():
        payload = request.get_json(silent=True) or {}
        try:
            produto_id = int(payload.get("produto_id"))
            preco_venda = float(payload.get("preco_venda_simulado"))
        except (TypeError, ValueError):
            return jsonify({"erro": "Informe um produto e um preço de venda válidos."}), 400

        salvar = bool(payload.get("salvar", True))

        conn = db_conn()
        try:
            prod = conn.execute(
                """
                SELECT p.*, c.nome AS categoria_nome
                FROM produtos p
                JOIN categorias c ON c.id = p.categoria_id
                WHERE p.id = ?
                """,
                (produto_id,),
            ).fetchone()
            if not prod:
                return jsonify({"erro": "Produto não encontrado."}), 404

            params = get_active_params(conn)
            try:
                custos = calcular_custo_produto(
                    float(prod["peso_gramas"]),
                    float(prod["tempo_impressao_horas"]),
                    params,
                )
                sim = calcular_simulacao(
                    custos["custo_total"],
                    preco_venda,
                    float(params["taxa_marketplace_pct"]),
                )
            except ValidationError as exc:
                return jsonify({"erro": str(exc)}), 400

            resultado: dict[str, Any] = {
                "produto_id": produto_id,
                "produto_nome": prod["nome"],
                "categoria_nome": prod["categoria_nome"],
                "parametro_id": params["id"],
                "preco_venda_simulado": sim["preco_venda"],
                "taxa_marketplace_pct": params["taxa_marketplace_pct"],
                **custos,
                **sim,
            }

            if salvar:
                cur = conn.execute(
                    """
                    INSERT INTO simulacoes (
                        produto_id, parametro_id, preco_venda_simulado,
                        custo_filamento, custo_energia, custo_depreciacao, custo_embalagem, custo_total,
                        taxa_marketplace_valor, valor_liquido, lucro_estimado, margem_lucro_pct
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        produto_id,
                        params["id"],
                        sim["preco_venda"],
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
                conn.commit()
                saved = conn.execute(
                    """
                    SELECT s.*, p.nome AS produto_nome, c.nome AS categoria_nome
                    FROM simulacoes s
                    JOIN produtos p ON p.id = s.produto_id
                    JOIN categorias c ON c.id = p.categoria_id
                    WHERE s.id = ?
                    """,
                    (cur.lastrowid,),
                ).fetchone()
                return jsonify(
                    {
                        "mensagem": "Simulação salva no histórico com sucesso.",
                        "simulacao": dict(saved),
                        "calculo": resultado,
                    }
                ), 201

            return jsonify({"calculo": resultado})
        finally:
            conn.close()

    @app.post("/api/simulacoes/<int:simulacao_id>/aplicar")
    def api_aplicar_simulacao(simulacao_id: int):
        conn = db_conn()
        try:
            sim = conn.execute("SELECT * FROM simulacoes WHERE id = ?", (simulacao_id,)).fetchone()
            if not sim:
                return jsonify({"erro": "Simulação não encontrada."}), 404
            conn.execute(
                """
                UPDATE produtos
                SET preco_venda_atual = ?,
                    atualizado_em = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (sim["preco_venda_simulado"], sim["produto_id"]),
            )
            conn.commit()
            return jsonify({"mensagem": "Preço simulado aplicado ao cadastro do produto com sucesso."})
        finally:
            conn.close()

    @app.delete("/api/simulacoes/<int:simulacao_id>")
    def api_delete_simulacao(simulacao_id: int):
        conn = db_conn()
        try:
            sim = conn.execute("SELECT id FROM simulacoes WHERE id = ?", (simulacao_id,)).fetchone()
            if not sim:
                return jsonify({"erro": "Simulação não encontrada."}), 404
            conn.execute("DELETE FROM simulacoes WHERE id = ?", (simulacao_id,))
            conn.commit()
            return jsonify({"mensagem": "Simulação removida do histórico."})
        finally:
            conn.close()

    def _query_relatorio(conn, args) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        busca = str(args.get("busca", "")).strip().lower()
        categoria_id = str(args.get("categoria_id", "")).strip()
        situacao = str(args.get("situacao", "todos")).strip().lower()
        ordenar = str(args.get("ordenar", "nome_asc")).strip().lower()

        params = get_active_params(conn)
        rows = conn.execute(
            """
            SELECT p.*, c.nome AS categoria_nome
            FROM produtos p
            JOIN categorias c ON c.id = p.categoria_id
            """
        ).fetchall()

        items = [enrich_produto(r, params) for r in rows]

        if busca:
            items = [i for i in items if busca in i["nome"].lower() or busca in i["categoria_nome"].lower()]
        if categoria_id:
            try:
                cid = int(categoria_id)
                items = [i for i in items if i["categoria_id"] == cid]
            except ValueError:
                pass
        if situacao == "lucro":
            items = [i for i in items if i["lucro_estimado"] >= 0]
        elif situacao == "prejuizo":
            items = [i for i in items if i["lucro_estimado"] < 0]

        sort_map = {
            "nome_asc": (lambda x: x["nome"].lower(), False),
            "lucro_desc": (lambda x: x["lucro_estimado"], True),
            "lucro_asc": (lambda x: x["lucro_estimado"], False),
            "custo_desc": (lambda x: x["custo_total"], True),
        }
        key_fn, reverse = sort_map.get(ordenar, sort_map["nome_asc"])
        items.sort(key=key_fn, reverse=reverse)

        total = len(items)
        lucrativos = sum(1 for i in items if i["lucro_estimado"] >= 0)
        prejuizo = total - lucrativos
        lucro_total = round(sum(i["lucro_estimado"] for i in items), 2)

        resumo = {
            "total_produtos": total,
            "produtos_lucrativos": lucrativos,
            "produtos_prejuizo": prejuizo,
            "lucro_total_estimado": lucro_total,
        }
        return items, resumo

    @app.get("/api/relatorio")
    def api_relatorio():
        conn = db_conn()
        try:
            items, resumo = _query_relatorio(conn, request.args)
            return jsonify({"itens": items, "resumo": resumo})
        finally:
            conn.close()

    @app.get("/api/relatorio/csv")
    def api_relatorio_csv():
        conn = db_conn()
        try:
            items, _ = _query_relatorio(conn, request.args)
            buf = io.StringIO()
            writer = csv.writer(buf, delimiter=";")
            writer.writerow(
                [
                    "Produto",
                    "Categoria",
                    "Peso (g)",
                    "Tempo (h)",
                    "Filamento (R$)",
                    "Energia (R$)",
                    "Depreciacao (R$)",
                    "Embalagem (R$)",
                    "Custo Total (R$)",
                    "Preco de Venda (R$)",
                    "Taxa Marketplace (R$)",
                    "Valor Liquido (R$)",
                    "Lucro Estimado (R$)",
                    "Margem (%)",
                ]
            )
            for item in items:
                writer.writerow(
                    [
                        item["nome"],
                        item["categoria_nome"],
                        f"{item['peso_gramas']:.2f}",
                        f"{item['tempo_impressao_horas']:.2f}",
                        f"{item['custo_filamento']:.2f}",
                        f"{item['custo_energia']:.2f}",
                        f"{item['custo_depreciacao']:.2f}",
                        f"{item['custo_embalagem']:.2f}",
                        f"{item['custo_total']:.2f}",
                        f"{item['preco_venda_atual']:.2f}",
                        f"{item['taxa_marketplace_valor']:.2f}",
                        f"{item['valor_liquido']:.2f}",
                        f"{item['lucro_estimado']:.2f}",
                        f"{item['margem_lucro_pct']:.2f}",
                    ]
                )
            csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
            return Response(
                csv_bytes,
                mimetype="text/csv; charset=utf-8",
                headers={
                    "Content-Disposition": "attachment; filename=relatorio_produtos_lucros_3d.csv"
                },
            )
        finally:
            conn.close()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
