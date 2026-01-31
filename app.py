import streamlit as st 
import pandas as pd
import plotly.express as px

#Configuração da página - Dashboard
#Definindo o título da página, o ícone e o layout para ocupar a largura inteira da página
st.set_page_config(
    page_title='Dashboard de Salários na Área de Dados',
    page_icon='📊',
    #Quando colocamos o layout como wide, estamos definindo que a página será larga
    layout='wide',
)
#Carregamento dos dados
df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

#Barra lateral Config
st.sidebar.header('Filtros🔍')

#Por ano
anos_disp = sorted(df['ano'].unique())
anos_sel = st.sidebar.multiselect('Ano', anos_disp, default=anos_disp)

#Por Senioridade
senioridade_disp = sorted(df['senioridade'].unique())
senioridade_sel = st.sidebar.multiselect('Senioridade', senioridade_disp, default=senioridade_disp)

#Por Tipo contratual
contratos_disp = sorted(df["contrato"].unique())
contratos_sel = st.sidebar.multiselect('Tipo de Contrato', contratos_disp, default=contratos_disp)

#Por Tamanho de Empresa
tamanhos_disp = sorted(df['tamanho_empresa'].unique())
tamanhos_sel = st.sidebar.multiselect('Tamanhos de Empresa', tamanhos_disp, default=tamanhos_disp)

#Filtragem dos dados que aparecem na tela principal - APLICAÇÃO DOS FILTROS
df_filter = df[
    (df['ano'].isin(anos_sel)) &
    (df['senioridade'].isin(senioridade_sel)) &
    (df['contrato'].isin(contratos_sel)) &
    (df['tamanho_empresa'].isin(tamanhos_sel))
]

#Conteúdo Principal
st.title('Dashboard De Análise de Salários na Área de Dados')
st.markdown('Explore os dados salarias na área de dados nos últimos anos. Utilize os filtros para navegar pelas informações.')

#Métricas Principais (KPI's)
st.subheader("Métricas gerais (Salário anual em USD)")

if not df_filter.empty:
    salario_medio = df_filter['usd'].mean()
    salario_max = df_filter['usd'].max()
    total_registros = df_filter.shape[0]
    cargo_freq = df_filter['cargo'].mode()[0]
else:
    salario_medio, salario_mediano, salario_max, total_registros, cargo_freq = 0, 0, 0, ''
      
col1, col2, col3, col4 = st.columns(4)
col1.metric('Salário médio', f'${salario_medio:,.0f}')
col2.metric('Salário máximo', f'${salario_max:,.0f}')
col3.metric('Total de registros', f'{total_registros:,}')
col4.metric('Cargo mais frequente', cargo_freq) 
    
st.markdown('---')

#Inserindo os gráficos
st.subheader('Gráficos')

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filter.empty:
        top_cargos = df_filter.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        graf_cargos= px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title='Top 10 cargos por salário médio',
            labels={'usd': 'Média Salarial por Ano (USD)', 'cargo':''})
        graf_cargos.update_layout(title_x=0.1, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(graf_cargos, use_container_width=True)
    else:
        st.warning('Nenhum dado para exibir no gráfico de cargos.')

with col_graf2:
    if not df_filter.empty:
        grafico_hist = px.histogram(
        df_filter,
        x='usd',
        nbins=30,
        title="Distribuição de salários anuais",
        labels={'usd': 'Faixa Salarial (USD)', 'count': ''}
        )
        grafico_hist.update_layout(title_x=0.1)
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning('Nenhum dado para exibir no gráfico de distribuição.')


col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not df_filter.empty:
        remoto_contagem = df_filter['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['tipo_trabalho', 'quantidade']
        graf_remoto = px.pie(
            remoto_contagem,
            names= 'tipo_trabalho',
            values= 'quantidade',
            title= 'Proporção dos tipos de trabalho',
            hole=0.5
        )
        graf_remoto.update_traces(textinfo='percent+label')
        graf_remoto.update_layout(title_x=0.1)
        st.plotly_chart(graf_remoto, use_container_width=True)
    else:
        st.warning('Nenhum dado para exibir no gráfico de tipos de trabalho')


with col_graf4:
    if not df_filter.empty:
        df_ds = df_filter[df_filter['cargo'] == 'Data Scientist']
        media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
        grafico_paises = px.choropleth(media_ds_pais,
            locations='residencia_iso3',
            color='usd',
            color_continuous_scale='rdylgn',
            title='Salário médio de Cientista de Dados por país',
            labels={'usd': 'Salário médio (USD)', 'residencia_iso3': 'País'})
        grafico_paises.update_layout(title_x=0.1)
        st.plotly_chart(grafico_paises, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de países.")

# --- Tabela de Dados Detalhados ---
st.subheader("Dados Detalhados")
st.dataframe(df_filter)

