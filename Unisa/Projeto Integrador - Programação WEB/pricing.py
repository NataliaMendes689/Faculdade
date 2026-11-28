"""Módulo de cálculo de custos, depreciação, taxas de marketplace e lucro em impressão 3D."""

from __future__ import annotations

from typing import Any, Mapping


class ValidationError(ValueError):
    """Erro lançado quando parâmetros de entrada ou valores de produto são inválidos."""


def _as_float(data: Mapping[str, Any], key: str, default: float | None = None) -> float:
    raw = data.get(key, default)
    if raw is None or raw == "":
        raise ValidationError(f"O campo '{key}' é obrigatório.")
    try:
        return float(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"O campo '{key}' deve ser um número válido.") from exc


def validar_parametros(payload: Mapping[str, Any]) -> dict[str, float]:
    """Valida e normaliza os parâmetros fixos de custo da produção em impressão 3D."""
    valor_impressora = _as_float(payload, "valor_impressora")
    vida_util_horas = _as_float(payload, "vida_util_horas")
    custo_kwh = _as_float(payload, "custo_kwh")
    potencia_watts = _as_float(payload, "potencia_watts")
    custo_filamento_kg = _as_float(payload, "custo_filamento_kg")
    custo_embalagem = _as_float(payload, "custo_embalagem")
    taxa_marketplace_pct = _as_float(payload, "taxa_marketplace_pct")
    multiplicador_sugestao = _as_float(payload, "multiplicador_sugestao", 3.0)

    if valor_impressora < 0:
        raise ValidationError("O valor da impressora não pode ser negativo.")
    if vida_util_horas <= 0:
        raise ValidationError("A vida útil da impressora deve ser maior que zero.")
    if custo_kwh < 0 or potencia_watts < 0 or custo_filamento_kg < 0 or custo_embalagem < 0:
        raise ValidationError("Os parâmetros de custo não podem ser negativos.")
    if not (0 <= taxa_marketplace_pct < 100):
        raise ValidationError("A taxa do marketplace deve estar entre 0% e 99,9%.")
    if multiplicador_sugestao < 1.0:
        raise ValidationError("O multiplicador de preço sugerido deve ser maior ou igual a 1,0.")

    return {
        "valor_impressora": round(valor_impressora, 2),
        "vida_util_horas": round(vida_util_horas, 2),
        "custo_kwh": round(custo_kwh, 4),
        "potencia_watts": round(potencia_watts, 2),
        "custo_filamento_kg": round(custo_filamento_kg, 2),
        "custo_embalagem": round(custo_embalagem, 2),
        "taxa_marketplace_pct": round(taxa_marketplace_pct, 2),
        "multiplicador_sugestao": round(multiplicador_sugestao, 2),
    }


def validar_produto(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Valida e normaliza os dados de entrada de um produto impresso em 3D."""
    nome = str(payload.get("nome", "")).strip()
    if not nome:
        raise ValidationError("O nome do produto é obrigatório.")

    raw_cat = payload.get("categoria_id")
    if raw_cat is None or raw_cat == "":
        raise ValidationError("A categoria do produto é obrigatória.")
    try:
        categoria_id = int(raw_cat)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Categoria inválida.") from exc

    peso_gramas = _as_float(payload, "peso_gramas")
    tempo_impressao_horas = _as_float(payload, "tempo_impressao_horas")
    preco_venda_atual = _as_float(payload, "preco_venda_atual", 0.0)
    descricao = str(payload.get("descricao", "")).strip()

    if peso_gramas < 0:
        raise ValidationError("O peso em gramas não pode ser negativo.")
    if tempo_impressao_horas < 0:
        raise ValidationError("O tempo de impressão em horas não pode ser negativo.")
    if preco_venda_atual < 0:
        raise ValidationError("O preço de venda não pode ser negativo.")

    return {
        "categoria_id": categoria_id,
        "nome": nome,
        "peso_gramas": round(peso_gramas, 2),
        "tempo_impressao_horas": round(tempo_impressao_horas, 2),
        "descricao": descricao,
        "preco_venda_atual": round(preco_venda_atual, 2),
    }


def calcular_taxas_horarias(params: Mapping[str, Any]) -> dict[str, float]:
    """Calcula os custos unitários de referência por grama de filamento e por hora de máquina."""
    valor_impressora = float(params["valor_impressora"])
    vida_util_horas = float(params["vida_util_horas"])
    custo_kwh = float(params["custo_kwh"])
    potencia_watts = float(params["potencia_watts"])
    custo_filamento_kg = float(params["custo_filamento_kg"])

    if vida_util_horas <= 0:
        raise ValidationError("A vida útil da impressora deve ser maior que zero.")

    custo_grama = custo_filamento_kg / 1000.0
    custo_hora_energia = (potencia_watts / 1000.0) * custo_kwh
    custo_hora_depreciacao = valor_impressora / vida_util_horas

    return {
        "custo_grama": round(custo_grama, 4),
        "custo_hora_energia": round(custo_hora_energia, 4),
        "custo_hora_depreciacao": round(custo_hora_depreciacao, 4),
    }


def calcular_custo_produto(
    peso_gramas: float,
    tempo_impressao_horas: float,
    params: Mapping[str, Any],
) -> dict[str, float]:
    """Calcula os custos de produção (filamento, energia, depreciação, embalagem) e preço sugerido."""
    if peso_gramas < 0 or tempo_impressao_horas < 0:
        raise ValidationError("Peso e tempo de impressão devem ser não negativos.")

    taxas = calcular_taxas_horarias(params)
    custo_filamento = peso_gramas * taxas["custo_grama"]
    custo_energia = tempo_impressao_horas * taxas["custo_hora_energia"]
    custo_depreciacao = tempo_impressao_horas * taxas["custo_hora_depreciacao"]
    custo_embalagem = float(params["custo_embalagem"])
    multiplicador = float(params.get("multiplicador_sugestao", 3.0))

    custo_total = custo_filamento + custo_energia + custo_depreciacao + custo_embalagem
    preco_sugerido = custo_total * multiplicador

    return {
        "custo_filamento": round(custo_filamento, 2),
        "custo_energia": round(custo_energia, 2),
        "custo_depreciacao": round(custo_depreciacao, 2),
        "custo_embalagem": round(custo_embalagem, 2),
        "custo_total": round(custo_total, 2),
        "preco_sugerido": round(preco_sugerido, 2),
    }


def calcular_simulacao(
    custo_total: float,
    preco_venda: float,
    taxa_marketplace_pct: float,
) -> dict[str, float]:
    """Calcula taxa do marketplace, valor líquido recebido, lucro estimado e margem percentual."""
    if preco_venda < 0:
        raise ValidationError("O preço de venda simulado não pode ser negativo.")
    if not (0 <= taxa_marketplace_pct < 100):
        raise ValidationError("A taxa do marketplace deve estar entre 0% e 99,9%.")

    taxa_marketplace_valor = preco_venda * (taxa_marketplace_pct / 100.0)
    valor_liquido = preco_venda - taxa_marketplace_valor
    lucro_estimado = valor_liquido - custo_total
    margem_lucro_pct = (lucro_estimado / preco_venda) * 100.0 if preco_venda > 0 else 0.0

    return {
        "preco_venda": round(preco_venda, 2),
        "taxa_marketplace_valor": round(taxa_marketplace_valor, 2),
        "valor_liquido": round(valor_liquido, 2),
        "lucro_estimado": round(lucro_estimado, 2),
        "margem_lucro_pct": round(margem_lucro_pct, 2),
    }
