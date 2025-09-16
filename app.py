import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io

# Configuração da página
st.set_page_config(
    page_title="Análise de Dados Interativa",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título principal
st.title("📊 Análise de Dados Interativa com Pandas e Streamlit")
st.markdown("---")

# Dados fictícios
@st.cache_data
def carregar_dados_ficticios():
    dados = {
        "Categoria": ["Alimentação", "Transporte", "Lazer", "Moradia", "Alimentação", 
                     "Transporte", "Lazer", "Moradia", "Alimentação", "Saúde"],
        "Descrição": ["Supermercado", "Uber", "Cinema", "Aluguel", "Restaurante", 
                     "Ônibus", "Show", "Condomínio", "Padaria", "Farmácia"],
        "Valor": [250.00, 35.50, 50.00, 1200.00, 80.00, 5.00, 150.00, 300.00, 25.00, 75.00],
        "Data": ["2025-09-10", "2025-09-11", "2025-09-12", "2025-09-13", "2025-09-14", 
                "2025-09-15", "2025-09-16", "2025-09-17", "2025-09-18", "2025-09-19"],
        "Método Pgto": ["Cartão", "Cartão", "Dinheiro", "Débito", "Cartão", 
                       "Dinheiro", "Cartão", "Débito", "Dinheiro", "Cartão"]
    }
    df = pd.DataFrame(dados)
    df['Data'] = pd.to_datetime(df['Data'])
    return df

# Sidebar
st.sidebar.header("🔧 Configurações")

# Opção de carregamento de dados
opcao_dados = st.sidebar.radio(
    "Escolha a fonte dos dados:",
    ["Dados Fictícios", "Upload de Arquivo"]
)

# Inicializar DataFrame
df = None

if opcao_dados == "Dados Fictícios":
    df = carregar_dados_ficticios()
    st.sidebar.success("✅ Dados fictícios carregados!")
    
elif opcao_dados == "Upload de Arquivo":
    arquivo_upload = st.sidebar.file_uploader(
        "Faça upload de um arquivo CSV ou Excel:",
        type=['csv', 'xlsx', 'xls']
    )
    
    if arquivo_upload is not None:
        try:
            if arquivo_upload.name.endswith('.csv'):
                df = pd.read_csv(arquivo_upload)
            else:
                df = pd.read_excel(arquivo_upload)
            st.sidebar.success("✅ Arquivo carregado com sucesso!")
        except Exception as e:
            st.sidebar.error(f"❌ Erro ao carregar arquivo: {e}")

# Verificar se temos dados para trabalhar
if df is not None:
    # Seção 1: Exibição dos Dados
    st.header("📋 Exibição dos Dados")
    
    # Tabs para organizar a exibição
    tab1, tab2, tab3 = st.tabs(["📊 Dados Completos", "📈 Estatísticas", "ℹ️ Informações Gerais"])
    
    with tab1:
        st.subheader("Tabela Interativa dos Dados")
        st.dataframe(df, use_container_width=True)
        
        # Opção de filtrar dados
        st.subheader("🔍 Filtros")
        col1, col2 = st.columns(2)
        
        with col1:
            if 'Categoria' in df.columns:
                categorias_selecionadas = st.multiselect(
                    "Filtrar por Categoria:",
                    options=df['Categoria'].unique(),
                    default=df['Categoria'].unique()
                )
                df_filtrado = df[df['Categoria'].isin(categorias_selecionadas)]
            else:
                df_filtrado = df
        
        with col2:
            if 'Data' in df.columns and pd.api.types.is_datetime64_any_dtype(df['Data']):
                data_min = df['Data'].min().date()
                data_max = df['Data'].max().date()
                intervalo_datas = st.date_input(
                    "Filtrar por período:",
                    value=(data_min, data_max),
                    min_value=data_min,
                    max_value=data_max
                )
                if len(intervalo_datas) == 2:
                    df_filtrado = df_filtrado[
                        (df_filtrado['Data'].dt.date >= intervalo_datas[0]) & 
                        (df_filtrado['Data'].dt.date <= intervalo_datas[1])
                    ]
        
        if not df_filtrado.empty:
            st.subheader("📊 Dados Filtrados")
            st.dataframe(df_filtrado, use_container_width=True)
        else:
            st.warning("⚠️ Nenhum dado encontrado com os filtros aplicados.")
    
    with tab2:
        st.subheader("📊 Estatísticas Descritivas")
        
        # Estatísticas para colunas numéricas
        colunas_numericas = df.select_dtypes(include=['number']).columns
        if len(colunas_numericas) > 0:
            st.write("**Estatísticas das Colunas Numéricas:**")
            st.dataframe(df[colunas_numericas].describe(), use_container_width=True)
        
        # Contagem de valores únicos para colunas categóricas
        colunas_categoricas = df.select_dtypes(include=['object']).columns
        if len(colunas_categoricas) > 0:
            st.write("**Contagem de Valores Únicos (Colunas Categóricas):**")
            for col in colunas_categoricas:
                st.write(f"**{col}:**")
                contagem = df[col].value_counts()
                st.dataframe(contagem.to_frame(name='Contagem'), use_container_width=True)
                st.write("---")
    
    with tab3:
        st.subheader("ℹ️ Informações Gerais do Dataset")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📏 Número de Linhas", df.shape[0])
        
        with col2:
            st.metric("📊 Número de Colunas", df.shape[1])
        
        with col3:
            st.metric("🔢 Valores Únicos", df.nunique().sum())
        
        with col4:
            st.metric("❌ Valores Nulos", df.isnull().sum().sum())
        
        st.write("**Tipos de Dados:**")
        tipos_dados = pd.DataFrame({
            'Coluna': df.columns,
            'Tipo': df.dtypes.astype(str),
            'Valores Únicos': df.nunique().values,
            'Valores Nulos': df.isnull().sum().values
        })
        st.dataframe(tipos_dados, use_container_width=True)
        
        # Verificar se há valores nulos
        if df.isnull().sum().sum() > 0:
            st.warning("⚠️ Atenção: Existem valores nulos no dataset.")
            st.write("**Distribuição de Valores Nulos por Coluna:**")
            nulos_por_coluna = df.isnull().sum()
            nulos_por_coluna = nulos_por_coluna[nulos_por_coluna > 0]
            st.dataframe(nulos_por_coluna.to_frame(name='Valores Nulos'), use_container_width=True)
    
    # Seção 2: Manipulação de Dados
    st.header("🔧 Manipulação de Dados")
    
    # Criar uma cópia do DataFrame para manipulação
    df_manipulado = df.copy()
    
    # Tabs para diferentes tipos de manipulação
    tab_calc, tab_group = st.tabs(["➕ Novos Campos", "📊 Agrupamentos"])
    
    with tab_calc:
        st.subheader("➕ Cálculo de Novos Campos")
        
        # Campo calculado baseado na data (se existir)
        if 'Data' in df.columns and pd.api.types.is_datetime64_any_dtype(df['Data']):
            st.write("**Campos baseados em Data:**")
            
            # Adicionar dia da semana
            df_manipulado['Dia_Semana'] = df_manipulado['Data'].dt.day_name()
            df_manipulado['Mês'] = df_manipulado['Data'].dt.month_name()
            df_manipulado['Ano'] = df_manipulado['Data'].dt.year
            
            col1, col2 = st.columns(2)
            with col1:
                st.write("✅ **Dia da Semana** adicionado")
                st.write("✅ **Mês** adicionado")
                st.write("✅ **Ano** adicionado")
        
        # Campo calculado baseado em valores numéricos
        colunas_numericas = df.select_dtypes(include=['number']).columns
        if len(colunas_numericas) > 0:
            st.write("**Campos baseados em Valores Numéricos:**")
            
            # Se temos uma coluna 'Valor', criar categorias
            if 'Valor' in df.columns:
                # Criar categorias de valor
                df_manipulado['Categoria_Valor'] = pd.cut(
                    df_manipulado['Valor'], 
                    bins=[0, 50, 200, 500, float('inf')], 
                    labels=['Baixo (≤50)', 'Médio (51-200)', 'Alto (201-500)', 'Muito Alto (>500)']
                )
                st.write("✅ **Categoria de Valor** adicionada (Baixo/Médio/Alto/Muito Alto)")
                
                # Calcular percentual do total
                total_geral = df_manipulado['Valor'].sum()
                df_manipulado['Percentual_Total'] = (df_manipulado['Valor'] / total_geral * 100).round(2)
                st.write("✅ **Percentual do Total** adicionado")
        
        # Exibir DataFrame com novos campos
        st.subheader("📊 DataFrame com Novos Campos")
        colunas_novas = [col for col in df_manipulado.columns if col not in df.columns]
        if colunas_novas:
            st.write(f"**Novos campos criados:** {', '.join(colunas_novas)}")
            st.dataframe(df_manipulado, use_container_width=True)
        else:
            st.info("ℹ️ Nenhum novo campo foi criado automaticamente. Isso pode ocorrer se o dataset não possui colunas de data ou numéricas adequadas.")
    
    with tab_group:
        st.subheader("📊 Agrupamentos e Resumos")
        
        # Agrupamento por categoria (se existir)
        if 'Categoria' in df.columns:
            st.write("**📈 Resumo por Categoria:**")
            
            if 'Valor' in df.columns:
                resumo_categoria = df_manipulado.groupby('Categoria').agg({
                    'Valor': ['sum', 'mean', 'count'],
                    'Descrição': 'count'
                }).round(2)
                
                # Simplificar nomes das colunas
                resumo_categoria.columns = ['Total', 'Média', 'Qtd_Transações', 'Qtd_Descrições']
                resumo_categoria = resumo_categoria.reset_index()
                
                st.dataframe(resumo_categoria, use_container_width=True)
                
                # Mostrar categoria com maior gasto
                categoria_maior = resumo_categoria.loc[resumo_categoria['Total'].idxmax(), 'Categoria']
                valor_maior = resumo_categoria['Total'].max()
                st.success(f"💰 **Categoria com maior gasto:** {categoria_maior} (R$ {valor_maior:,.2f})")
            else:
                resumo_categoria = df_manipulado['Categoria'].value_counts().reset_index()
                resumo_categoria.columns = ['Categoria', 'Contagem']
                st.dataframe(resumo_categoria, use_container_width=True)
        
        # Agrupamento por método de pagamento (se existir)
        if 'Método Pgto' in df.columns:
            st.write("**💳 Resumo por Método de Pagamento:**")
            
            if 'Valor' in df.columns:
                resumo_pagamento = df_manipulado.groupby('Método Pgto').agg({
                    'Valor': ['sum', 'mean', 'count']
                }).round(2)
                
                resumo_pagamento.columns = ['Total', 'Média', 'Qtd_Transações']
                resumo_pagamento = resumo_pagamento.reset_index()
                
                st.dataframe(resumo_pagamento, use_container_width=True)
            else:
                resumo_pagamento = df_manipulado['Método Pgto'].value_counts().reset_index()
                resumo_pagamento.columns = ['Método Pgto', 'Contagem']
                st.dataframe(resumo_pagamento, use_container_width=True)
        
        # Agrupamento por período (se temos data)
        if 'Data' in df.columns and pd.api.types.is_datetime64_any_dtype(df['Data']):
            st.write("**📅 Resumo por Período:**")
            
            # Agrupamento por mês
            if 'Valor' in df.columns:
                df_manipulado['Ano_Mês'] = df_manipulado['Data'].dt.to_period('M')
                resumo_mensal = df_manipulado.groupby('Ano_Mês').agg({
                    'Valor': ['sum', 'mean', 'count']
                }).round(2)
                
                resumo_mensal.columns = ['Total', 'Média', 'Qtd_Transações']
                resumo_mensal = resumo_mensal.reset_index()
                resumo_mensal['Ano_Mês'] = resumo_mensal['Ano_Mês'].astype(str)
                
                st.dataframe(resumo_mensal, use_container_width=True)
        
        # Estatísticas gerais
        if 'Valor' in df.columns:
            st.write("**📊 Estatísticas Gerais:**")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("💰 Total Geral", f"R$ {df_manipulado['Valor'].sum():,.2f}")
            
            with col2:
                st.metric("📊 Média", f"R$ {df_manipulado['Valor'].mean():,.2f}")
            
            with col3:
                st.metric("📈 Maior Valor", f"R$ {df_manipulado['Valor'].max():,.2f}")
            
            with col4:
                st.metric("📉 Menor Valor", f"R$ {df_manipulado['Valor'].min():,.2f}")
    
    # Seção 3: Visualização de Dados
    st.header("📈 Visualização de Dados")
    
    # Tabs para diferentes tipos de gráficos
    tab_bar, tab_pie, tab_line, tab_scatter = st.tabs(["📊 Gráfico de Barras", "🥧 Gráfico de Pizza", "📈 Gráfico de Linha", "🔍 Gráfico de Dispersão"])
    
    with tab_bar:
        st.subheader("📊 Gráficos de Barras")
        
        # Gráfico de barras por categoria
        if 'Categoria' in df.columns and 'Valor' in df.columns:
            resumo_categoria = df_manipulado.groupby('Categoria')['Valor'].sum().reset_index()
            
            fig_bar_categoria = px.bar(
                resumo_categoria, 
                x='Categoria', 
                y='Valor',
                title='Total de Gastos por Categoria',
                labels={'Valor': 'Valor (R$)', 'Categoria': 'Categoria'},
                color='Valor',
                color_continuous_scale='viridis'
            )
            fig_bar_categoria.update_layout(
                xaxis_tickangle=-45,
                height=500,
                showlegend=False
            )
            st.plotly_chart(fig_bar_categoria, use_container_width=True)
        
        # Gráfico de barras por método de pagamento
        if 'Método Pgto' in df.columns and 'Valor' in df.columns:
            resumo_pagamento = df_manipulado.groupby('Método Pgto')['Valor'].sum().reset_index()
            
            fig_bar_pagamento = px.bar(
                resumo_pagamento, 
                x='Método Pgto', 
                y='Valor',
                title='Total de Gastos por Método de Pagamento',
                labels={'Valor': 'Valor (R$)', 'Método Pgto': 'Método de Pagamento'},
                color='Valor',
                color_continuous_scale='plasma'
            )
            fig_bar_pagamento.update_layout(height=400)
            st.plotly_chart(fig_bar_pagamento, use_container_width=True)
    
    with tab_pie:
        st.subheader("🥧 Gráficos de Pizza")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Pizza por categoria
            if 'Categoria' in df.columns and 'Valor' in df.columns:
                resumo_categoria = df_manipulado.groupby('Categoria')['Valor'].sum().reset_index()
                
                fig_pie_categoria = px.pie(
                    resumo_categoria, 
                    values='Valor', 
                    names='Categoria',
                    title='Distribuição de Gastos por Categoria'
                )
                fig_pie_categoria.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie_categoria, use_container_width=True)
        
        with col2:
            # Pizza por método de pagamento
            if 'Método Pgto' in df.columns and 'Valor' in df.columns:
                resumo_pagamento = df_manipulado.groupby('Método Pgto')['Valor'].sum().reset_index()
                
                fig_pie_pagamento = px.pie(
                    resumo_pagamento, 
                    values='Valor', 
                    names='Método Pgto',
                    title='Distribuição por Método de Pagamento'
                )
                fig_pie_pagamento.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie_pagamento, use_container_width=True)
    
    with tab_line:
        st.subheader("📈 Gráficos de Linha")
        
        # Gráfico de linha temporal (se temos data)
        if 'Data' in df.columns and pd.api.types.is_datetime64_any_dtype(df['Data']) and 'Valor' in df.columns:
            # Gastos por dia
            gastos_diarios = df_manipulado.groupby('Data')['Valor'].sum().reset_index()
            
            fig_line_diario = px.line(
                gastos_diarios, 
                x='Data', 
                y='Valor',
                title='Evolução dos Gastos ao Longo do Tempo',
                labels={'Valor': 'Valor (R$)', 'Data': 'Data'},
                markers=True
            )
            fig_line_diario.update_layout(height=500)
            st.plotly_chart(fig_line_diario, use_container_width=True)
            
            # Gastos acumulados
            gastos_diarios['Valor_Acumulado'] = gastos_diarios['Valor'].cumsum()
            
            fig_line_acumulado = px.line(
                gastos_diarios, 
                x='Data', 
                y='Valor_Acumulado',
                title='Gastos Acumulados ao Longo do Tempo',
                labels={'Valor_Acumulado': 'Valor Acumulado (R$)', 'Data': 'Data'},
                markers=True
            )
            fig_line_acumulado.update_layout(height=400)
            st.plotly_chart(fig_line_acumulado, use_container_width=True)
        else:
            st.info("ℹ️ Gráficos de linha requerem uma coluna de data válida.")
    
    with tab_scatter:
        st.subheader("🔍 Gráfico de Dispersão")
        
        # Gráfico de dispersão (se temos múltiplas colunas numéricas)
        colunas_numericas = df.select_dtypes(include=['number']).columns.tolist()
        
        if len(colunas_numericas) >= 2:
            col1, col2 = st.columns(2)
            
            with col1:
                eixo_x = st.selectbox("Selecione o eixo X:", colunas_numericas, key="scatter_x")
            
            with col2:
                eixo_y = st.selectbox("Selecione o eixo Y:", colunas_numericas, key="scatter_y")
            
            if eixo_x != eixo_y:
                # Cor por categoria se disponível
                color_col = 'Categoria' if 'Categoria' in df.columns else None
                
                fig_scatter = px.scatter(
                    df_manipulado, 
                    x=eixo_x, 
                    y=eixo_y,
                    color=color_col,
                    title=f'Dispersão: {eixo_x} vs {eixo_y}',
                    hover_data=['Descrição'] if 'Descrição' in df.columns else None
                )
                fig_scatter.update_layout(height=500)
                st.plotly_chart(fig_scatter, use_container_width=True)
            else:
                st.warning("⚠️ Por favor, selecione eixos diferentes para X e Y.")
        
        elif 'Valor' in df.columns:
            # Gráfico de dispersão simples com índice
            df_temp = df_manipulado.reset_index()
            
            fig_scatter_simples = px.scatter(
                df_temp, 
                x='index', 
                y='Valor',
                color='Categoria' if 'Categoria' in df.columns else None,
                title='Dispersão dos Valores por Índice',
                labels={'index': 'Índice da Transação', 'Valor': 'Valor (R$)'},
                hover_data=['Descrição'] if 'Descrição' in df.columns else None
            )
            fig_scatter_simples.update_layout(height=500)
            st.plotly_chart(fig_scatter_simples, use_container_width=True)
        
        else:
            st.info("ℹ️ Gráficos de dispersão requerem pelo menos uma coluna numérica.")
    
    # Seção 4: Exportação de Dados
    st.header("💾 Exportação de Dados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Dados Originais")
        
        # Converter DataFrame para CSV
        csv_original = df.to_csv(index=False).encode('utf-8')
        
        st.download_button(
            label="📥 Baixar Dados Originais (CSV)",
            data=csv_original,
            file_name='dados_originais.csv',
            mime='text/csv',
            help="Baixar os dados originais em formato CSV"
        )
        
        # Converter DataFrame para Excel
        buffer_original = io.BytesIO()
        with pd.ExcelWriter(buffer_original, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Dados_Originais', index=False)
        
        st.download_button(
            label="📥 Baixar Dados Originais (Excel)",
            data=buffer_original.getvalue(),
            file_name='dados_originais.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            help="Baixar os dados originais em formato Excel"
        )
    
    with col2:
        st.subheader("🔧 Dados Manipulados")
        
        # Converter DataFrame manipulado para CSV
        csv_manipulado = df_manipulado.to_csv(index=False).encode('utf-8')
        
        st.download_button(
            label="📥 Baixar Dados Manipulados (CSV)",
            data=csv_manipulado,
            file_name='dados_manipulados.csv',
            mime='text/csv',
            help="Baixar os dados com novos campos calculados em formato CSV"
        )
        
        # Converter DataFrame manipulado para Excel
        buffer_manipulado = io.BytesIO()
        with pd.ExcelWriter(buffer_manipulado, engine='openpyxl') as writer:
            df_manipulado.to_excel(writer, sheet_name='Dados_Manipulados', index=False)
        
        st.download_button(
            label="📥 Baixar Dados Manipulados (Excel)",
            data=buffer_manipulado.getvalue(),
            file_name='dados_manipulados.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            help="Baixar os dados com novos campos calculados em formato Excel"
        )
    
    # Seção de resumos
    st.subheader("📈 Resumos e Relatórios")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Resumo por categoria
        if 'Categoria' in df.columns and 'Valor' in df.columns:
            resumo_categoria = df_manipulado.groupby('Categoria').agg({
                'Valor': ['sum', 'mean', 'count']
            }).round(2)
            resumo_categoria.columns = ['Total', 'Média', 'Qtd_Transações']
            resumo_categoria = resumo_categoria.reset_index()
            
            csv_categoria = resumo_categoria.to_csv(index=False).encode('utf-8')
            
            st.download_button(
                label="📊 Resumo por Categoria (CSV)",
                data=csv_categoria,
                file_name='resumo_categoria.csv',
                mime='text/csv',
                help="Baixar resumo agrupado por categoria"
            )
    
    with col2:
        # Resumo por método de pagamento
        if 'Método Pgto' in df.columns and 'Valor' in df.columns:
            resumo_pagamento = df_manipulado.groupby('Método Pgto').agg({
                'Valor': ['sum', 'mean', 'count']
            }).round(2)
            resumo_pagamento.columns = ['Total', 'Média', 'Qtd_Transações']
            resumo_pagamento = resumo_pagamento.reset_index()
            
            csv_pagamento = resumo_pagamento.to_csv(index=False).encode('utf-8')
            
            st.download_button(
                label="💳 Resumo por Pagamento (CSV)",
                data=csv_pagamento,
                file_name='resumo_pagamento.csv',
                mime='text/csv',
                help="Baixar resumo agrupado por método de pagamento"
            )
    
    with col3:
        # Resumo temporal (se disponível)
        if 'Data' in df.columns and pd.api.types.is_datetime64_any_dtype(df['Data']) and 'Valor' in df.columns:
            df_temp = df_manipulado.copy()
            df_temp['Ano_Mês'] = df_temp['Data'].dt.to_period('M')
            resumo_temporal = df_temp.groupby('Ano_Mês').agg({
                'Valor': ['sum', 'mean', 'count']
            }).round(2)
            resumo_temporal.columns = ['Total', 'Média', 'Qtd_Transações']
            resumo_temporal = resumo_temporal.reset_index()
            resumo_temporal['Ano_Mês'] = resumo_temporal['Ano_Mês'].astype(str)
            
            csv_temporal = resumo_temporal.to_csv(index=False).encode('utf-8')
            
            st.download_button(
                label="📅 Resumo Temporal (CSV)",
                data=csv_temporal,
                file_name='resumo_temporal.csv',
                mime='text/csv',
                help="Baixar resumo agrupado por período"
            )
    
    # Relatório completo em Excel
    st.subheader("📋 Relatório Completo")
    
    # Criar um arquivo Excel com múltiplas abas
    buffer_completo = io.BytesIO()
    with pd.ExcelWriter(buffer_completo, engine='openpyxl') as writer:
        # Aba 1: Dados originais
        df.to_excel(writer, sheet_name='Dados_Originais', index=False)
        
        # Aba 2: Dados manipulados
        df_manipulado.to_excel(writer, sheet_name='Dados_Manipulados', index=False)
        
        # Aba 3: Resumo por categoria (se disponível)
        if 'Categoria' in df.columns and 'Valor' in df.columns:
            resumo_categoria.to_excel(writer, sheet_name='Resumo_Categoria', index=False)
        
        # Aba 4: Resumo por pagamento (se disponível)
        if 'Método Pgto' in df.columns and 'Valor' in df.columns:
            resumo_pagamento.to_excel(writer, sheet_name='Resumo_Pagamento', index=False)
        
        # Aba 5: Resumo temporal (se disponível)
        if 'Data' in df.columns and pd.api.types.is_datetime64_any_dtype(df['Data']) and 'Valor' in df.columns:
            resumo_temporal.to_excel(writer, sheet_name='Resumo_Temporal', index=False)
    
    st.download_button(
        label="📊 Baixar Relatório Completo (Excel)",
        data=buffer_completo.getvalue(),
        file_name='relatorio_completo.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        help="Baixar relatório completo com todas as análises em um arquivo Excel com múltiplas abas"
    )
    
    # Informações sobre os downloads
    st.info("""
    💡 **Dicas sobre os downloads:**
    - **CSV**: Formato universal, compatível com qualquer planilha
    - **Excel**: Formato nativo do Microsoft Excel, preserva formatação
    - **Relatório Completo**: Arquivo Excel com múltiplas abas organizadas por tipo de análise
    """)

else:
    st.warning("⚠️ Por favor, selecione uma fonte de dados na barra lateral.")
