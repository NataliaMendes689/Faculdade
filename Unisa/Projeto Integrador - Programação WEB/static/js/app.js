(() => {
  "use strict";

  function brl(valor) {
    const num = Number(valor || 0);
    return num.toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL",
    });
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function showToast(msg, type = "success") {
    const container = document.getElementById("toast-container");
    if (!container) return;
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    container.appendChild(el);
    setTimeout(() => {
      el.remove();
    }, 3400);
  }

  async function api(url, options = {}) {
    const opts = {
      headers: { "Content-Type": "application/json" },
      ...options,
    };
    const res = await fetch(url, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.erro || "Erro ao processar a requisição.");
    }
    return data;
  }

  function lucroBadge(valor) {
    const num = Number(valor || 0);
    const cls = num >= 0 ? "pill-pos" : "pill-neg";
    return `<span class="pill-lucro ${cls}">${brl(num)}</span>`;
  }

  // -------------------------------------------------------------------
  // Dashboard
  // -------------------------------------------------------------------
  async function initDashboard() {
    try {
      const data = await api("/api/dashboard");
      document.getElementById("kpi-total").textContent = data.total_produtos;
      document.getElementById("kpi-lucrativos").textContent = data.produtos_lucrativos;
      document.getElementById("kpi-prejuizo").textContent = data.produtos_prejuizo;

      const mediaEl = document.getElementById("kpi-lucro-medio");
      mediaEl.textContent = brl(data.lucro_medio);
      mediaEl.classList.toggle("text-success", data.lucro_medio >= 0);
      mediaEl.classList.toggle("text-danger", data.lucro_medio < 0);

      // Gráfico de rosca SVG
      const total = data.total_produtos || 0;
      const circ = 2 * Math.PI * 68; // ~427.26
      const pctLucro = total > 0 ? data.produtos_lucrativos / total : 0;
      const lenLucro = pctLucro * circ;
      const lenPrejuizo = circ - lenLucro;

      const lucroArc = document.getElementById("donut-lucro");
      const prejArc = document.getElementById("donut-prejuizo");
      if (lucroArc && prejArc) {
        lucroArc.setAttribute("stroke-dasharray", `${lenLucro.toFixed(2)} ${circ.toFixed(2)}`);
        prejArc.setAttribute("stroke-dasharray", `${lenPrejuizo.toFixed(2)} ${circ.toFixed(2)}`);
        prejArc.setAttribute("stroke-dashoffset", `-${lenLucro.toFixed(2)}`);
      }
      document.getElementById("donut-percent").textContent = `${Math.round(pctLucro * 100)}%`;
      document.getElementById("legend-lucro").textContent = data.produtos_lucrativos;
      document.getElementById("legend-prejuizo").textContent = data.produtos_prejuizo;

      const topBody = document.getElementById("top-lucrativos-body");
      topBody.innerHTML = data.top_lucrativos.length
        ? data.top_lucrativos
            .map(
              (p) => `
            <tr>
              <td><strong>${escapeHtml(p.nome)}</strong></td>
              <td>${brl(p.custo_total)}</td>
              <td>${brl(p.preco_venda_atual)}</td>
              <td>${lucroBadge(p.lucro_estimado)}</td>
            </tr>`
            )
            .join("")
        : `<tr><td colspan="4" class="empty-cell">Nenhum produto cadastrado.</td></tr>`;

      const alertBody = document.getElementById("alertas-prejuizo-body");
      alertBody.innerHTML = data.alertas_prejuizo.length
        ? data.alertas_prejuizo
            .map(
              (p) => `
            <tr>
              <td><strong>${escapeHtml(p.nome)}</strong></td>
              <td>${brl(p.custo_total)}</td>
              <td>${brl(p.preco_venda_atual)}</td>
              <td>${lucroBadge(p.lucro_estimado)}</td>
            </tr>`
            )
            .join("")
        : `<tr><td colspan="4" class="empty-cell">Nenhum item em prejuízo no momento.</td></tr>`;
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------------------------------------------------------
  // Parâmetros de Custo
  // -------------------------------------------------------------------
  async function initParametros() {
    const form = document.getElementById("form-parametros");
    const fields = [
      "valor_impressora",
      "vida_util_horas",
      "custo_kwh",
      "potencia_watts",
      "custo_filamento_kg",
      "custo_embalagem",
      "taxa_marketplace_pct",
      "multiplicador_sugestao",
    ];
    let snapshot = null;

    function updateTaxasPreview() {
      const valImp = Number(document.getElementById("valor_impressora").value || 0);
      const vida = Number(document.getElementById("vida_util_horas").value || 1);
      const kwh = Number(document.getElementById("custo_kwh").value || 0);
      const watts = Number(document.getElementById("potencia_watts").value || 0);
      const filKg = Number(document.getElementById("custo_filamento_kg").value || 0);

      const grama = filKg / 1000;
      const energia = (watts / 1000) * kwh;
      const deprec = vida > 0 ? valImp / vida : 0;

      document.getElementById("taxa-grama").textContent = `R$ ${grama.toFixed(4)}/g`;
      document.getElementById("taxa-energia").textContent = `R$ ${energia.toFixed(4)}/h`;
      document.getElementById("taxa-depreciacao").textContent = `R$ ${deprec.toFixed(4)}/h`;
    }

    function fillForm(params) {
      fields.forEach((f) => {
        const el = document.getElementById(f);
        if (el && params[f] !== undefined) el.value = params[f];
      });
      updateTaxasPreview();
    }

    async function load() {
      try {
        const data = await api("/api/parametros");
        snapshot = data.parametros;
        fillForm(snapshot);
      } catch (err) {
        showToast(err.message, "error");
      }
    }

    fields.forEach((f) => {
      document.getElementById(f)?.addEventListener("input", updateTaxasPreview);
    });

    document.getElementById("btn-cancelar-parametros")?.addEventListener("click", () => {
      if (snapshot) fillForm(snapshot);
      showToast("Alterações descartadas.", "success");
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {};
      fields.forEach((f) => {
        payload[f] = Number(document.getElementById(f).value);
      });
      try {
        const res = await api("/api/parametros", {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        snapshot = res.parametros;
        fillForm(snapshot);
        showToast(res.mensagem, "success");
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    await load();
  }

  // -------------------------------------------------------------------
  // Cadastro de Produtos
  // -------------------------------------------------------------------
  async function initProdutos() {
    const form = document.getElementById("form-produto");
    const catSelect = document.getElementById("prod-categoria");
    const tbody = document.getElementById("produtos-tbody");
    let produtosCache = [];

    function resetPreview() {
      ["prev-filamento", "prev-energia", "prev-depreciacao", "prev-embalagem", "prev-total"].forEach((id) => {
        document.getElementById(id).textContent = "R$ ---";
      });
      document.getElementById("prev-sugerido").textContent = "Preço sugerido (3×): R$ ---";
    }

    function limparFormulario() {
      form.reset();
      document.getElementById("produto-id").value = "";
      document.getElementById("prod-preco-atual").value = "0";
      document.getElementById("btn-salvar-produto").textContent = "Salvar produto";
      resetPreview();
    }

    async function calcularPreview(silent = false) {
      const peso = document.getElementById("prod-peso").value;
      const tempo = document.getElementById("prod-tempo").value;
      if (peso === "" || tempo === "") {
        if (!silent) showToast("Informe peso e tempo de impressão para calcular.", "error");
        return;
      }
      try {
        const res = await api("/api/calcular-custo", {
          method: "POST",
          body: JSON.stringify({
            peso_gramas: Number(peso),
            tempo_impressao_horas: Number(tempo),
          }),
        });
        document.getElementById("prev-filamento").textContent = brl(res.custo_filamento);
        document.getElementById("prev-energia").textContent = brl(res.custo_energia);
        document.getElementById("prev-depreciacao").textContent = brl(res.custo_depreciacao);
        document.getElementById("prev-embalagem").textContent = brl(res.custo_embalagem);
        document.getElementById("prev-total").textContent = brl(res.custo_total);
        document.getElementById("prev-sugerido").textContent = `Preço sugerido: ${brl(res.preco_sugerido)}`;
      } catch (err) {
        if (!silent) showToast(err.message, "error");
      }
    }

    async function loadCategorias() {
      const data = await api("/api/categorias");
      catSelect.innerHTML =
        `<option value="">Selecione...</option>` +
        data.categorias
          .map((c) => `<option value="${c.id}">${escapeHtml(c.nome)}</option>`)
          .join("");
    }

    async function loadProdutos() {
      const data = await api("/api/produtos");
      produtosCache = data.produtos;
      document.getElementById("produtos-count").textContent = `${produtosCache.length} itens`;
      tbody.innerHTML = produtosCache.length
        ? produtosCache
            .map(
              (p) => `
            <tr>
              <td><strong>${escapeHtml(p.nome)}</strong></td>
              <td>${escapeHtml(p.categoria_nome)}</td>
              <td>${Number(p.peso_gramas).toFixed(2)}</td>
              <td>${Number(p.tempo_impressao_horas).toFixed(2)}</td>
              <td>${brl(p.custo_total)}</td>
              <td>${brl(p.preco_venda_atual)}</td>
              <td>${lucroBadge(p.lucro_estimado)}</td>
              <td>
                <div class="actions-cell">
                  <button type="button" class="btn btn-secondary btn-sm btn-editar" data-id="${p.id}">Editar</button>
                  <button type="button" class="btn btn-danger-sm btn-sm btn-excluir" data-id="${p.id}">Excluir</button>
                </div>
              </td>
            </tr>`
            )
            .join("")
        : `<tr><td colspan="8" class="empty-cell">Nenhum produto cadastrado.</td></tr>`;
    }

    document.getElementById("prod-peso")?.addEventListener("input", () => calcularPreview(true));
    document.getElementById("prod-tempo")?.addEventListener("input", () => calcularPreview(true));
    document.getElementById("btn-calcular-custo")?.addEventListener("click", () => calcularPreview(false));
    document.getElementById("btn-limpar-produto")?.addEventListener("click", limparFormulario);

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = document.getElementById("produto-id").value;
      const payload = {
        nome: document.getElementById("prod-nome").value,
        categoria_id: Number(document.getElementById("prod-categoria").value),
        peso_gramas: Number(document.getElementById("prod-peso").value),
        tempo_impressao_horas: Number(document.getElementById("prod-tempo").value),
        preco_venda_atual: Number(document.getElementById("prod-preco-atual").value || 0),
        descricao: document.getElementById("prod-descricao").value,
      };
      try {
        const res = id
          ? await api(`/api/produtos/${id}`, { method: "PUT", body: JSON.stringify(payload) })
          : await api("/api/produtos", { method: "POST", body: JSON.stringify(payload) });
        showToast(res.mensagem, "success");
        limparFormulario();
        await loadProdutos();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    tbody.addEventListener("click", async (e) => {
      const btn = e.target.closest("button");
      if (!btn) return;
      const id = Number(btn.dataset.id);
      if (btn.classList.contains("btn-editar")) {
        const prod = produtosCache.find((p) => p.id === id);
        if (!prod) return;
        document.getElementById("produto-id").value = prod.id;
        document.getElementById("prod-nome").value = prod.nome;
        document.getElementById("prod-categoria").value = prod.categoria_id;
        document.getElementById("prod-peso").value = prod.peso_gramas;
        document.getElementById("prod-tempo").value = prod.tempo_impressao_horas;
        document.getElementById("prod-preco-atual").value = prod.preco_venda_atual;
        document.getElementById("prod-descricao").value = prod.descricao || "";
        document.getElementById("btn-salvar-produto").textContent = "Atualizar produto";
        await calcularPreview(true);
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else if (btn.classList.contains("btn-excluir")) {
        try {
          const res = await api(`/api/produtos/${id}`, { method: "DELETE" });
          showToast(res.mensagem, "success");
          await loadProdutos();
        } catch (err) {
          showToast(err.message, "error");
        }
      }
    });

    try {
      await loadCategorias();
      await loadProdutos();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------------------------------------------------------
  // Simulação de Preço e Lucro
  // -------------------------------------------------------------------
  async function initSimulacoes() {
    const form = document.getElementById("form-simulacao");
    const prodSelect = document.getElementById("sim-produto");
    const precoInput = document.getElementById("sim-preco");
    const tbody = document.getElementById("simulacoes-tbody");
    let produtosCache = [];

    function resetCards() {
      ["sim-custo-total", "sim-taxa-valor", "sim-liquido", "sim-lucro"].forEach((id) => {
        document.getElementById(id).textContent = "R$ ---";
      });
      document.getElementById("sim-taxa-pct").textContent = "--";
      document.getElementById("sim-margem").textContent = "Margem sobre venda: --%";
      const box = document.getElementById("sim-lucro-box");
      box.className = "calc-box calc-box-highlight";
    }

    function updateMeta() {
      const pid = Number(prodSelect.value);
      const prod = produtosCache.find((p) => p.id === pid);
      const metaEl = document.getElementById("sim-product-meta");
      if (!prod) {
        metaEl.innerHTML = "<span>Peso: -- g</span><span>Tempo: -- h</span><span>Sugerido: R$ --</span>";
        return;
      }
      metaEl.innerHTML = `<span>Peso: ${prod.peso_gramas} g</span><span>Tempo: ${prod.tempo_impressao_horas} h</span><span>Sugerido: ${brl(prod.preco_sugerido)}</span>`;
    }

    async function calcularSimulacao(salvar) {
      const pid = Number(prodSelect.value);
      const preco = precoInput.value;
      if (!pid || preco === "") {
        showToast("Selecione um produto e informe o preço de venda.", "error");
        return;
      }
      try {
        const res = await api("/api/simulacoes", {
          method: "POST",
          body: JSON.stringify({
            produto_id: pid,
            preco_venda_simulado: Number(preco),
            salvar,
          }),
        });
        const c = res.calculo;
        document.getElementById("sim-custo-total").textContent = brl(c.custo_total);
        document.getElementById("sim-taxa-pct").textContent = Number(c.taxa_marketplace_pct).toFixed(0);
        document.getElementById("sim-taxa-valor").textContent = brl(c.taxa_marketplace_valor);
        document.getElementById("sim-liquido").textContent = brl(c.valor_liquido);
        document.getElementById("sim-lucro").textContent = brl(c.lucro_estimado);
        document.getElementById("sim-margem").textContent = `Margem sobre venda: ${Number(c.margem_lucro_pct).toFixed(1)}%`;

        const box = document.getElementById("sim-lucro-box");
        box.className = c.lucro_estimado >= 0 ? "calc-box calc-box-success" : "calc-box calc-box-danger";

        if (salvar) {
          showToast(res.mensagem, "success");
          await loadHistorico();
        }
      } catch (err) {
        showToast(err.message, "error");
      }
    }

    async function loadProdutos() {
      const data = await api("/api/produtos");
      produtosCache = data.produtos;
      prodSelect.innerHTML =
        `<option value="">Selecione um produto...</option>` +
        produtosCache
          .map((p) => `<option value="${p.id}">${escapeHtml(p.nome)}</option>`)
          .join("");
    }

    async function loadHistorico() {
      const data = await api("/api/simulacoes");
      const sims = data.simulacoes;
      document.getElementById("sims-count").textContent = `${sims.length} registros`;
      tbody.innerHTML = sims.length
        ? sims
            .map(
              (s) => `
            <tr>
              <td><strong>${escapeHtml(s.produto_nome)}</strong></td>
              <td>${brl(s.custo_total)}</td>
              <td>${brl(s.preco_venda_simulado)}</td>
              <td>${brl(s.taxa_marketplace_valor)}</td>
              <td>${brl(s.valor_liquido)}</td>
              <td>${lucroBadge(s.lucro_estimado)}</td>
              <td>${Number(s.margem_lucro_pct).toFixed(1)}%</td>
              <td>
                <div class="actions-cell">
                  <button type="button" class="btn btn-outline btn-sm btn-aplicar" data-id="${s.id}">Aplicar preço</button>
                  <button type="button" class="btn btn-danger-sm btn-sm btn-excluir-sim" data-id="${s.id}">Excluir</button>
                </div>
              </td>
            </tr>`
            )
            .join("")
        : `<tr><td colspan="8" class="empty-cell">Nenhuma simulação salva ainda.</td></tr>`;
    }

    prodSelect.addEventListener("change", () => {
      updateMeta();
      if (prodSelect.value && precoInput.value !== "") {
        calcularSimulacao(false);
      }
    });

    document.getElementById("btn-calcular-sim")?.addEventListener("click", () => calcularSimulacao(false));
    document.getElementById("btn-limpar-sim")?.addEventListener("click", () => {
      form.reset();
      updateMeta();
      resetCards();
    });

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      calcularSimulacao(true);
    });

    tbody.addEventListener("click", async (e) => {
      const btn = e.target.closest("button");
      if (!btn) return;
      const id = Number(btn.dataset.id);
      if (btn.classList.contains("btn-aplicar")) {
        try {
          const res = await api(`/api/simulacoes/${id}/aplicar`, { method: "POST" });
          showToast(res.mensagem, "success");
        } catch (err) {
          showToast(err.message, "error");
        }
      } else if (btn.classList.contains("btn-excluir-sim")) {
        try {
          const res = await api(`/api/simulacoes/${id}`, { method: "DELETE" });
          showToast(res.mensagem, "success");
          await loadHistorico();
        } catch (err) {
          showToast(err.message, "error");
        }
      }
    });

    try {
      await Promise.all([loadProdutos(), loadHistorico()]);
      const qs = new URLSearchParams(window.location.search);
      const qProd = qs.get("produto_id");
      const qPreco = qs.get("preco");
      if (qProd) {
        prodSelect.value = qProd;
        updateMeta();
        if (qPreco) {
          precoInput.value = qPreco;
          await calcularSimulacao(false);
        }
      }
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------------------------------------------------------
  // Relatórios
  // -------------------------------------------------------------------
  async function initRelatorios() {
    const buscaEl = document.getElementById("filtro-busca");
    const catEl = document.getElementById("filtro-categoria");
    const ordEl = document.getElementById("filtro-ordenar");
    const prejEl = document.getElementById("filtro-apenas-prejuizo");
    const tbody = document.getElementById("relatorio-tbody");
    const csvBtn = document.getElementById("btn-exportar-csv");

    function buildQuery() {
      const params = new URLSearchParams();
      if (buscaEl.value.trim()) params.set("busca", buscaEl.value.trim());
      if (catEl.value) params.set("categoria_id", catEl.value);
      if (prejEl.checked) params.set("situacao", "prejuizo");
      if (ordEl.value) params.set("ordenar", ordEl.value);
      return params.toString();
    }

    async function loadRelatorio() {
      const qs = buildQuery();
      csvBtn.href = `/api/relatorio/csv${qs ? `?${qs}` : ""}`;
      try {
        const data = await api(`/api/relatorio${qs ? `?${qs}` : ""}`);
        const r = data.resumo;
        document.getElementById("rel-total").textContent = r.total_produtos;
        document.getElementById("rel-lucrativos").textContent = r.produtos_lucrativos;
        document.getElementById("rel-prejuizo").textContent = r.produtos_prejuizo;
        const ltEl = document.getElementById("rel-lucro-total");
        ltEl.textContent = brl(r.lucro_total_estimado);
        ltEl.classList.toggle("text-success", r.lucro_total_estimado >= 0);
        ltEl.classList.toggle("text-danger", r.lucro_total_estimado < 0);

        tbody.innerHTML = data.itens.length
          ? data.itens
              .map(
                (i) => `
              <tr>
                <td><strong>${escapeHtml(i.nome)}</strong></td>
                <td>${escapeHtml(i.categoria_nome)}</td>
                <td>${brl(i.custo_total)}</td>
                <td>${brl(i.preco_venda_atual)}</td>
                <td>${brl(i.taxa_marketplace_valor)}</td>
                <td>${lucroBadge(i.lucro_estimado)}</td>
                <td>${Number(i.margem_lucro_pct).toFixed(1)}%</td>
              </tr>`
              )
              .join("")
          : `<tr><td colspan="7" class="empty-cell">Nenhum produto encontrado para os filtros selecionados.</td></tr>`;
      } catch (err) {
        showToast(err.message, "error");
      }
    }

    try {
      const cats = await api("/api/categorias");
      catEl.innerHTML =
        `<option value="">Todas as categorias</option>` +
        cats.categorias.map((c) => `<option value="${c.id}">${escapeHtml(c.nome)}</option>`).join("");
      [buscaEl, catEl, ordEl, prejEl].forEach((el) => {
        el.addEventListener("input", loadRelatorio);
        el.addEventListener("change", loadRelatorio);
      });
      await loadRelatorio();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  window.Calc3D = {
    initDashboard,
    initParametros,
    initProdutos,
    initSimulacoes,
    initRelatorios,
  };
})();
