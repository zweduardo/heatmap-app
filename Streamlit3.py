# --- REQUISITOS ---
# Antes de rodar, certifique-se de que todas as bibliotecas estão instaladas.
# Abra seu terminal e execute o comando abaixo:
# pip install -r requirements.txt

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy.stats import spearmanr, pearsonr
import io

# --- Configuração da Página ---
st.set_page_config(page_title="Gerador de Gráficos para Pesquisa", page_icon="📊", layout="wide")
st.title("📊 Gerador de Gráficos: Heatmap, Sankey e Pairplot")
st.markdown("""
Esta ferramenta foi desenvolvida para facilitar a criação de gráficos de alta qualidade para publicações científicas.
Carregue sua planilha Excel para começar.
""")

# --- Função Auxiliar para Download ---
def get_image_download_link(fig, filename, format, dpi=300):
    buf = io.BytesIO()
    if format == "png":
        fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
        mime = "image/png"
    elif format == "svg":
        fig.savefig(buf, format="svg", bbox_inches="tight")
        mime = "image/svg+xml"
    elif format == "pdf":
        fig.savefig(buf, format="pdf", bbox_inches="tight")
        mime = "application/pdf"
    return buf.getvalue(), f"{filename}.{format}", mime

def get_plotly_download_link(fig, filename, format, scale=3):
    buf = io.BytesIO()
    fig.write_image(buf, format=format, scale=scale)
    return buf.getvalue(), f"{filename}.{format}", f"image/{format}"


# --- Upload do Arquivo ---
uploaded_file = st.file_uploader("Selecione a planilha Excel (.xlsx, .xls)", type=["xlsx", "xls"])

if uploaded_file:
    try:
        df = pd.read_excel(uploaded_file, engine='openpyxl')
        
        # --- Validação e Preview dos Dados ---
        with st.expander("🔍 Visualizar Dados e Estatísticas", expanded=False):
            st.dataframe(df.head())
            st.write("**Estatísticas Descritivas:**")
            st.write(df.describe())
            st.info(f"A planilha possui {df.shape[0]} linhas e {df.shape[1]} colunas.")

        # --- Identificação de Colunas Categóricas para Agrupamento ---
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
        numeric_columns = df.select_dtypes(include=['float64', 'int64']).columns.tolist()

        if not numeric_columns:
            st.error("❌ A planilha não contém colunas numéricas suficientes para análise.")
            st.stop()


        # --- BARRA LATERAL COM OPÇÕES GERAIS ---
        st.sidebar.header("⚙️ Opções Gerais")
        fig_width = st.sidebar.number_input("Largura da Imagem (polegadas)", min_value=4, max_value=50, value=10)
        fig_height = st.sidebar.number_input("Altura da Imagem (polegadas)", min_value=4, max_value=50, value=8)
        
        # --- Seleção Global de Grupo (Opcional) ---
        st.sidebar.divider()
        st.sidebar.subheader("📦 Agrupamento de Dados")
        
        use_grouping = False
        selected_group_col = None
        selected_group_val = None
        
        if categorical_columns:
            use_grouping = st.sidebar.checkbox("Filtrar por Grupo/Categoria?", value=False)
            if use_grouping:
                selected_group_col = st.sidebar.selectbox("Escolha a coluna de grupo:", categorical_columns)
                unique_groups = df[selected_group_col].unique().tolist()
                selected_group_val = st.sidebar.selectbox(f"Selecione o grupo em '{selected_group_col}':", unique_groups)
        else:
            st.sidebar.info("Nenhuma coluna de texto encontrada para agrupar.")

        # Aplica o filtro globalmente para facilitar
        if use_grouping and selected_group_col and selected_group_val:
            df_active = df[df[selected_group_col] == selected_group_val].copy()
            group_suffix = f" - {selected_group_val}"
        else:
            df_active = df.copy()
            group_suffix = " - Geral"

        # Refiltra colunas numéricas após filtro de linhas (caso alguma coluna vire constante/NaN)
        df_numeric_active = df_active.select_dtypes(include=['float64', 'int64'])

        # ==============================================================================
        # SEPARAÇÃO EM ABAS
        # ==============================================================================
        tab1, tab2, tab3, tab4 = st.tabs(["Heatmap (Estático)", "Heatmap (Interativo)", "Sankey (Fluxos)", "Pairplot (Densidade)"])

        # --- ABA 1: HEATMAP ESTÁTICO (SEABORN) ---
        with tab1:
            st.header("Heatmap Estático (Publicação)")
            st.caption("Ideal para exportar figuras estáticas (PNG, PDF) para artigos.")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                corr_method = st.selectbox("Método:", ["Spearman", "Pearson"], key="h1_method", help="Spearman: Relações não lineares / Pearson: Relações lineares")
            with col2:
                p_value_threshold = st.number_input("Limiar de p-valor:", value=0.05, format="%.3f", step=0.01, key="h1_p")
            with col3:
                display_val = st.selectbox("Exibir:", ["Coeficiente (r)", "p-valor"], key="h1_disp")

            col_x_sel = st.multiselect("Variáveis Eixo X:", numeric_columns, default=numeric_columns[:5], key="h1_x")
            col_y_sel = st.multiselect("Variáveis Eixo Y:", numeric_columns, default=numeric_columns[:5], key="h1_y")
            
            plot_title = st.text_input("Título do Gráfico:", f"Correlação ({corr_method}){group_suffix}", key="h1_title")

            if st.button("Gerar Heatmap Estático", type="primary"):
                if not col_x_sel or not col_y_sel:
                    st.warning("Selecione variáveis para os eixos X e Y.")
                else:
                    with st.spinner("Calculando..."):
                        # Matrizes
                        corr_mat = pd.DataFrame(index=col_y_sel, columns=col_x_sel, dtype=float)
                        p_mat = pd.DataFrame(index=col_y_sel, columns=col_x_sel, dtype=float)
                        
                        func = spearmanr if corr_method == "Spearman" else pearsonr
                        
                        for y in col_y_sel:
                            for x in col_x_sel:
                                tmp = df_active[[x, y]].dropna()
                                if len(tmp) < 3:
                                    c, p = np.nan, np.nan
                                else:
                                    res = func(tmp[x], tmp[y])
                                    if corr_method == "Spearman":
                                        c, p = res.correlation, res.pvalue
                                    else:
                                        c, p = res
                                corr_mat.loc[y, x] = c
                                p_mat.loc[y, x] = p
                        
                        # Plot
                        fig, ax = plt.subplots(figsize=(fig_width, fig_height))
                        
                        annot_data = corr_mat if display_val.startswith("Coeficiente") else p_mat
                        mask_sig = p_mat > p_value_threshold # True onde NÃO é significativo

                        sns.heatmap(
                            corr_mat.astype(float), 
                            annot=annot_data.astype(float), 
                            fmt=".2f", 
                            cmap="coolwarm", 
                            vmin=-1, vmax=1, 
                            center=0,
                            ax=ax,
                            cbar_kws={'label': f'Coeficiente de {corr_method}'}
                        )
                        
                        # Hachurar não significativos
                        # Iterar cells para hachura manual se necessário ou usar mask com cor diferente
                        # Simpler approach for hatching in seaborn is complex, using text color or rectangles
                        for y_idx, y_col in enumerate(col_y_sel):
                            for x_idx, x_col in enumerate(col_x_sel):
                                if mask_sig.loc[y_col, x_col]:
                                    # Adiciona um 'X' ou hachura
                                    ax.text(x_idx + 0.5, y_idx + 0.5, "X", ha='center', va='center', color='black', fontsize=20, alpha=0.3)

                        ax.set_title(plot_title, pad=20)
                        plt.xticks(rotation=45, ha='right')
                        
                        st.pyplot(fig)
                        
                        # Downloads
                        st.subheader("📥 Downloads")
                        d1, d2, d3 = st.columns(3)
                        b_png, n_png, m_png = get_image_download_link(fig, "heatmap", "png")
                        b_svg, n_svg, m_svg = get_image_download_link(fig, "heatmap", "svg")
                        b_pdf, n_pdf, m_pdf = get_image_download_link(fig, "heatmap", "pdf")
                        
                        d1.download_button("PNG (Imagem)", b_png, n_png, m_png)
                        d2.download_button("SVG (Vetorial)", b_svg, n_svg, m_svg)
                        d3.download_button("PDF (Documento)", b_pdf, n_pdf, m_pdf)

        # --- ABA 2: HEATMAP INTERATIVO (PLOTLY) ---
        with tab2:
            st.header("Heatmap Interativo (Exploração)")
            st.caption("Passe o mouse para ver valores exatos. Ideal para apresentações digitais.")
            
            # Reutiliza seleções se quiser, ou cria novas. Vamos criar novas para flexibilidade.
            i_corr_method = st.selectbox("Método:", ["Spearman", "Pearson"], key="h2_method")
            i_col_x = st.multiselect("Variáveis X:", numeric_columns, default=numeric_columns[:5], key="h2_x")
            i_col_y = st.multiselect("Variáveis Y:", numeric_columns, default=numeric_columns[:5], key="h2_y")
            
            if st.button("Gerar Heatmap Interativo", type="secondary"):
                if not i_col_x or not i_col_y:
                    st.warning("Selecione variáveis.")
                else:
                    with st.spinner("Gerando..."):
                         # Cálculo similar (poderia ser função, mas mantendo simples aqui)
                        # ... (cálculo de matrizes identico ao anterior)
                        # Para brevidade, usando pandas corr direto, mas p-valor precisa de loop
                        
                        c_mat = pd.DataFrame(index=i_col_y, columns=i_col_x, dtype=float)
                        p_mat = pd.DataFrame(index=i_col_y, columns=i_col_x, dtype=float)
                        func = spearmanr if i_corr_method == "Spearman" else pearsonr

                        for y in i_col_y:
                            for x in i_col_x:
                                tmp = df_active[[x, y]].dropna()
                                if len(tmp) < 3:
                                    c, p = np.nan, 1.0
                                else:
                                    res = func(tmp[x], tmp[y])
                                    if i_corr_method == "Spearman":
                                        c, p = res.correlation, res.pvalue
                                    else:
                                        c, p = res
                                c_mat.loc[y, x] = c
                                p_mat.loc[y, x] = p
                        
                        # Texto Hover
                        hover = []
                        for y in i_col_y:
                            row = []
                            for x in i_col_x:
                                c = c_mat.loc[y, x]
                                p = p_mat.loc[y, x]
                                row.append(f"X: {x}<br>Y: {y}<br>Corr: {c:.3f}<br>p-valor: {p:.4f}")
                            hover.append(row)
                            
                        fig = px.imshow(
                            c_mat, x=i_col_x, y=i_col_y,
                            color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                            aspect="auto"
                        )
                        fig.update_traces(hovertemplate="%{customdata}", customdata=hover)
                        fig.update_layout(title=f"Heatmap Interativo - {group_suffix}", width=fig_width*80, height=fig_height*80)
                        
                        # Marca não significativos
                        # Em plotly é complexo adicionar formas para cada célula individualmente de forma performática.
                        # Vamos adicionar anotação de texto 'X' ou '*'
                        
                        annotations = []
                        for i, y in enumerate(i_col_y):
                            for j, x in enumerate(i_col_x):
                                p = p_mat.loc[y, x]
                                val = c_mat.loc[y, x]
                                txt = f"{val:.2f}"
                                color = "white" if abs(val) > 0.5 else "black"
                                if p > 0.05:
                                    txt += " (NS)" # Not Significant
                                
                                annotations.append(dict(
                                    x=x, y=y, text=txt, showarrow=False, font=dict(color=color)
                                ))
                        fig.update_layout(annotations=annotations)

                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Download PNG
                        # Plotly static export requires kaleidoscope, might fall back to html
                        st.subheader("📥 Download")
                        # Usando html export que é nativo e robusto
                        buf = io.BytesIO()
                        fig.write_html(buf)
                        st.download_button("Baixar como HTML Interativo", buf.getvalue(), "heatmap.html", "text/html")


        # --- ABA 3: SANKEY (FLUXOS) ---
        with tab3:
            st.header("Gráfico de Sankey")
            st.caption("Visualize transições entre categorias (Ex: Estágio I -> Estágio II).")
            
            # Necessita de colunas categóricas
            if len(categorical_columns) < 2:
                st.warning("Você precisa de pelo menos 2 colunas categóricas para um Sankey (Origem e Destino).")
            else:
                c1, c2 = st.columns(2)
                src = c1.selectbox("Origem (Antes):", categorical_columns, index=0)
                tgt = c2.selectbox("Destino (Depois):", categorical_columns, index=1 if len(categorical_columns)>1 else 0)
                
                if st.button("Gerar Sankey"):
                    sankey_df = df_active.groupby([src, tgt]).size().reset_index(name='count')
                    
                    # Mapear labels para indices
                    all_nodes = list(pd.concat([sankey_df[src], sankey_df[tgt]]).unique())
                    node_map = {node: i for i, node in enumerate(all_nodes)}
                    
                    fig = go.Figure(data=[go.Sankey(
                        node=dict(
                            pad=15, thickness=20, line=dict(color="black", width=0.5),
                            label=all_nodes, color="blue"
                        ),
                        link=dict(
                            source=sankey_df[src].map(node_map),
                            target=sankey_df[tgt].map(node_map),
                            value=sankey_df['count']
                        )
                    )])
                    
                    fig.update_layout(title_text=f"Fluxo: {src} -> {tgt} {group_suffix}", font_size=12)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Export SVG using plotly helper function or similar approach if configured
                    st.info("Para exportar em alta resolução, use a barra de ferramentas do próprio gráfico (topo direito).")


        # --- ABA 4: PAIRPLOT ---
        with tab4:
            st.header("Análise de Pares (Pairplot)")
            st.warning("⚠️ Pode ser lento com muitas variáveis.")
            
            pp_vars = st.multiselect("Selecione Variáveis (Máx 6 sugerido):", numeric_columns, default=numeric_columns[:4], key="pp_vars")
            pp_hue = st.selectbox("Colorir por (Hue):", [None] + categorical_columns, key="pp_hue")
            
            if st.button("Gerar Pairplot"):
                if not pp_vars:
                    st.warning("Selecione variáveis.")
                else:
                    with st.spinner("Gerando Pairplot..."):
                        # Filtrar dados
                        cols_needed = pp_vars + ([pp_hue] if pp_hue else [])
                        data_plot = df_active[cols_needed].dropna()
                        
                        pair_plot = sns.pairplot(data_plot, vars=pp_vars, hue=pp_hue, diag_kind="kde", plot_kws={'alpha': 0.6})
                        pair_plot.fig.suptitle(f"Pairplot {group_suffix}", y=1.02)
                        
                        st.pyplot(pair_plot.fig)
                        
                        st.subheader("📥 Downloads")
                        d1, d2, d3 = st.columns(3)
                        b_png, n_png, m_png = get_image_download_link(pair_plot.fig, "pairplot", "png")
                        b_pdf, n_pdf, m_pdf = get_image_download_link(pair_plot.fig, "pairplot", "pdf")
                        
                        d1.download_button("PNG", b_png, n_png, m_png)
                        d2.download_button("PDF", b_pdf, n_pdf, m_pdf)

    except Exception as e:
        st.error(f"Erro ao processar o arquivo: {e}")
        st.write("Verifique se o arquivo é um Excel válido e se não há células mescladas no cabeçalho.")

else:
    st.info("👆 Faça o upload de uma planilha no menu acima para começar.")