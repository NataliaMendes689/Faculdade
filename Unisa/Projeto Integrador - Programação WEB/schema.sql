PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS parametros_custo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    valor_impressora REAL NOT NULL CHECK (valor_impressora >= 0),
    vida_util_horas REAL NOT NULL CHECK (vida_util_horas > 0),
    custo_kwh REAL NOT NULL CHECK (custo_kwh >= 0),
    potencia_watts REAL NOT NULL CHECK (potencia_watts >= 0),
    custo_filamento_kg REAL NOT NULL CHECK (custo_filamento_kg >= 0),
    custo_embalagem REAL NOT NULL CHECK (custo_embalagem >= 0),
    taxa_marketplace_pct REAL NOT NULL CHECK (taxa_marketplace_pct >= 0 AND taxa_marketplace_pct < 100),
    multiplicador_sugestao REAL NOT NULL DEFAULT 3.0 CHECK (multiplicador_sugestao >= 1.0),
    atualizado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    descricao TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria_id INTEGER NOT NULL,
    nome TEXT NOT NULL,
    peso_gramas REAL NOT NULL CHECK (peso_gramas >= 0),
    tempo_impressao_horas REAL NOT NULL CHECK (tempo_impressao_horas >= 0),
    descricao TEXT NOT NULL DEFAULT '',
    preco_venda_atual REAL NOT NULL DEFAULT 0 CHECK (preco_venda_atual >= 0),
    criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    atualizado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS simulacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto_id INTEGER NOT NULL,
    parametro_id INTEGER NOT NULL,
    preco_venda_simulado REAL NOT NULL CHECK (preco_venda_simulado >= 0),
    custo_filamento REAL NOT NULL,
    custo_energia REAL NOT NULL,
    custo_depreciacao REAL NOT NULL,
    custo_embalagem REAL NOT NULL,
    custo_total REAL NOT NULL,
    taxa_marketplace_valor REAL NOT NULL,
    valor_liquido REAL NOT NULL,
    lucro_estimado REAL NOT NULL,
    margem_lucro_pct REAL NOT NULL,
    criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (produto_id) REFERENCES produtos(id) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (parametro_id) REFERENCES parametros_custo(id) ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_produtos_categoria ON produtos(categoria_id);
CREATE INDEX IF NOT EXISTS idx_simulacoes_produto ON simulacoes(produto_id);
