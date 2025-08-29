import pandas as pd
import os

# Diretório dos CSVs
data_dir = os.path.join(os.path.dirname(__file__), 'data')

# Função para carregar CSV com encoding adequado
def load_csv(file_path):
    try:
        return pd.read_csv(file_path, encoding='utf-8')
    except UnicodeDecodeError:
        return pd.read_csv(file_path, encoding='latin1')

# Verifica e renomeia os CSVs baixados
def renomear_csvs(data_dir):
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    if len(csv_files) != 3:
        raise ValueError(f"Esperados 3 CSVs em {data_dir}, encontrados {len(csv_files)}: {csv_files}")
    
    tipos_programa = ['consumo', 'producao', 'escolar']
    for i, csv_file in enumerate(sorted(csv_files, key=lambda x: os.path.getctime(os.path.join(data_dir, x)))):
        old_path = os.path.join(data_dir, csv_file)
        new_name = f'dados_fonte_{tipos_programa[i]}.csv'
        new_path = os.path.join(data_dir, new_name)
        os.replace(old_path, new_path)
        print(f"Renomeado {csv_file} para {new_name}")

# Executa a renomeação
os.makedirs(data_dir, exist_ok=True)
renomear_csvs(data_dir)

# Carrega os CSVs renomeados
df_consumo = load_csv(os.path.join(data_dir, 'dados_fonte_consumo.csv'))
df_producao = load_csv(os.path.join(data_dir, 'dados_fonte_producao.csv'))
df_escolar = load_csv(os.path.join(data_dir, 'dados_fonte_escolar.csv'))

# Renomeia colunas para padronizar
df_consumo = df_consumo.rename(columns={
    'Código': 'codigo',
    'Unidade Territorial': 'municipio',
    'UF': 'uf',
    'Referência': 'mes',
    'Cisternas familiares de água para consumo (1ª água) entregues pelo MDS (Acumulado)': 'consumo',
    'Data de atualização': 'data_atualizacao'
})
df_producao = df_producao.rename(columns={
    'Código': 'codigo',
    'Unidade Territorial': 'municipio',
    'UF': 'uf',
    'Referência': 'mes',
    'Cisternas familiares de água para produção (2ª água) entregues pelo MDS (Acumulado)': 'producao',
    'Data de atualização': 'data_atualizacao'
})
df_escolar = df_escolar.rename(columns={
    'Código': 'codigo',
    'Unidade Territorial': 'municipio',
    'UF': 'uf',
    'Referência': 'mes',
    'Cisternas Escolares entregues pelo MDS  (Acumulado)': 'escolar',
    'Data de atualização': 'data_atualizacao'
})

# Merge dos DataFrames usando 'codigo', 'municipio', 'uf', 'mes' como chaves
df_harmonizado = df_consumo[['codigo', 'municipio', 'uf', 'mes', 'consumo', 'data_atualizacao']].copy()
df_harmonizado = df_harmonizado.merge(df_producao[['codigo', 'mes', 'producao']], on=['codigo', 'mes'], how='outer', suffixes=('', '_drop'))
df_harmonizado = df_harmonizado.merge(df_escolar[['codigo', 'mes', 'escolar']], on=['codigo', 'mes'], how='outer')

# Remove duplicatas e preenche valores ausentes
df_harmonizado = df_harmonizado.groupby(['codigo', 'municipio', 'uf', 'mes', 'data_atualizacao']).agg({
    'consumo': 'first',
    'producao': 'first',
    'escolar': 'first'
}).reset_index()

# Preenche NaN com 0 para consumo, producao e escolar
df_harmonizado[['consumo', 'producao', 'escolar']] = df_harmonizado[['consumo', 'producao', 'escolar']].fillna(0)

# Converte tipos
df_harmonizado['codigo'] = df_harmonizado['codigo'].astype(str)
df_harmonizado['mes'] = df_harmonizado['mes'].astype(str)
df_harmonizado['data_atualizacao'] = pd.to_datetime(df_harmonizado['data_atualizacao'], format='%d/%m/%Y', errors='coerce').fillna(pd.Timestamp('1900-01-01'))

# Seleciona apenas as colunas solicitadas (uf, municipio, mes, consumo, producao, escolar)
df_final = df_harmonizado[['uf', 'municipio', 'mes', 'consumo', 'producao', 'escolar']]

# Salva o resultado
df_final.to_csv(os.path.join(data_dir, 'dados_harmonizados.csv'), index=False, encoding='utf-8')
print("Dados harmonizados salvos em data/dados_harmonizados.csv")
print(df_final.head())  # Imprime as primeiras linhas para verificação