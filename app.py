import pandas as pd
import streamlit as st
st.set_page_config(page_title="Calculadora de Margem", page_icon="🛒", layout="wide")
st.title("🛒 Calculadora de Margem e Preço")
st.caption("Descubra a margem real de cada produto e o preço sugerido.")

st.sidebar.header("Parâmetros da loja")
impostos = st.sidebar.number_input("Impostos sobre a venda (%)", 0.0, 50.0, 8.0, 0.5)
despesas_fixas = st.sidebar.number_input("Despesas fixas (% do faturamento)", 0.0, 50.0, 15.0, 0.5)
margem_desejada = st.sidebar.number_input("Margem de lucro desejada (%)", 0.0, 50.0, 5.0, 0.5)

percentual_sobre_venda = (impostos + despesas_fixas) / 100

st.subheader("Produtos")
exemplo = pd.DataFrame(
    {
        "Produto": ["Arroz 5kg", "Feijão 1kg", "Óleo 900ml"],
        "Custo de compra (R$)": [22.50, 6.80, 5.90],
        "Frete por unidade (R$)": [0.40, 0.15, 0.12],
        "Perda (%)": [1.0, 2.0, 0.5],
        "Preço atual (R$)": [27.90, 8.49, 7.29],
    }
)
produtos = st.data_editor(exemplo, num_rows="dynamic", width="stretch")

produtos = produtos.dropna(subset=["Custo de compra (R$)", "Preço atual (R$)"]).copy()
produtos = produtos.fillna({"Frete por unidade (R$)": 0, "Perda (%)": 0})


def calcular(linha):
    custo = linha["Custo de compra (R$)"] + linha["Frete por unidade (R$)"]
    custo_efetivo = custo / (1 - linha["Perda (%)"] / 100)
    preco = linha["Preço atual (R$)"]
    lucro = preco - custo_efetivo - preco * percentual_sobre_venda
    margem_real = (lucro / preco) * 100 if preco > 0 else 0
    divisor = 1 - percentual_sobre_venda - margem_desejada / 100
    preco_sugerido = custo_efetivo / divisor if divisor > 0 else None

    if margem_real < 0:
        situacao = "🔴 Prejuízo"
    elif margem_real < margem_desejada:
        situacao = "🟡 Abaixo da meta"
    else:
        situacao = "🟢 OK"

    return pd.Series(
        {
            "Custo efetivo (R$)": round(custo_efetivo, 2),
            "Lucro por unidade (R$)": round(lucro, 2),
            "Margem real (%)": round(margem_real, 1),
            "Preço sugerido (R$)": round(preco_sugerido, 2) if preco_sugerido else None,
            "Situação": situacao,
        }
    )


if percentual_sobre_venda + margem_desejada / 100 >= 1:
    st.error("Impostos + despesas + margem passam de 100%. Revise os parâmetros.")
    st.stop()

if produtos.empty:
    st.info("Adicione pelo menos um produto com custo e preço.")
    st.stop()

resultado = pd.concat(
    [produtos[["Produto", "Preço atual (R$)"]], produtos.apply(calcular, axis=1)], axis=1
)

st.subheader("Resultado")
col1, col2, col3 = st.columns(3)
col1.metric("Produtos analisados", len(resultado))
col2.metric("Com prejuízo", int((resultado["Margem real (%)"] < 0).sum()))
col3.metric("Margem média", f"{resultado['Margem real (%)'].mean():.1f}%")

st.dataframe(resultado, width="stretch", hide_index=True)

st.download_button(
    "⬇️ Baixar resultado (CSV)",
    data=resultado.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
    file_name="resultado_margem.csv",
    mime="text/csv",
)