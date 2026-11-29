# Calc3D — Sistema Web para Cálculo de Custo e Lucro em Produção com Impressão 3D

![Calc3D Web](../../docs/capas/09-calc3d-flask-python.png)

Aplicação web desenvolvida para o **Projeto Integrador: Programação WEB** (UNISA — Curso Superior de Tecnologia em Análise e Desenvolvimento de Sistemas), dando continuidade ao estudo de caso em microempreendimento de impressão 3D com persistência em banco de dados relacional.

## Tecnologias Utilizadas

- **Back-end:** Python 3.13 + Flask 3.1
- **Banco de Dados:** SQLite 3 (modelo relacional normalizado em 3FN com chaves estrangeiras)
- **Front-end:** HTML5, CSS3 (identidade visual em tons bege/terrosos) e JavaScript (Fetch API)
- **Testes Automatizados:** Pytest

## Estrutura do Projeto

```text
sistema-web-3d/
├── app.py              # Aplicação Flask (rotas HTML e API REST)
├── database.py         # Conexão SQLite, inicialização de esquema e carga inicial
├── pricing.py          # Regras de cálculo (filamento, energia, depreciação, taxas e lucro)
├── schema.sql          # DDL relacional (parametros_custo, categorias, produtos, simulacoes)
├── requirements.txt    # Dependências da aplicação
├── static/
│   ├── css/style.css   # Folha de estilos responsiva
│   ├── img/mascote.png # Mascote visual do microempreendimento
│   └── js/app.js       # Lógica assíncrona das telas e gráficos SVG
├── templates/          # Templates Jinja2 (dashboard, parâmetros, produtos, simulações, relatórios)
└── tests/test_app.py   # Suíte de testes unitários e de integração
```

## Como Executar Localmente

1. Crie e ative um ambiente virtual Python:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Instale as dependências:
   ```powershell
   pip install -r requirements.txt
   ```
3. Execute a aplicação:
   ```powershell
   python app.py
   ```
4. Acesse no navegador: `http://127.0.0.1:5000`

Na primeira execução, o arquivo `calc3d.db` é criado automaticamente a partir de `schema.sql` e populado com os parâmetros e itens base do estudo de caso.

## Testes Automatizados

```powershell
pytest -v
```

## Relatório do Projeto

- [PE_2026_Projeto Integrador Programacao WEB_6090931.pdf](./docs/PE_2026_Projeto%20Integrador%20Programacao%20WEB_6090931.pdf)
