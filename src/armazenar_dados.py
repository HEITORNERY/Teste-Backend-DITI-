import pandas as pd
import psycopg2
import os

# Diretório dos CSVs
data_dir = os.path.join(os.path.dirname(__file__), 'data')

# Carrega os dados harmonizados
df = pd.read_csv(os.path.join(data_dir, 'dados_harmonizados.csv'), encoding='utf-8')

# Configurações do banco (ajuste com suas credenciais)
conn_params = {
    'dbname': 'desafio_diti',
    'user': 'postgres',
    'password': '1234',  # Substitua pela sua senha do PostgreSQL
    'host': 'localhost',
    'port': 5432
}

cursor = None  # Variável de controle para o cursor
try:
    print("Conectando ao banco de dados...")
    conn = psycopg2.connect(**conn_params)
    cursor = conn.cursor()  # Inicializa o cursor dentro do try
    
    print("Criando tabela cisternas...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cisternas (
        uf TEXT,
        municipio TEXT,
        mes TEXT,
        consumo FLOAT,
        producao FLOAT,
        escolar FLOAT,
        CONSTRAINT unique_cisternas UNIQUE (uf, municipio, mes)
    );
    """)
    conn.commit()
    print("Tabela cisternas criada ou já existente.")
    
    print("Inserindo dados...")
    for _, row in df.iterrows():
        cursor.execute("""
        INSERT INTO cisternas (uf, municipio, mes, consumo, producao, escolar)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (uf, municipio, mes) DO UPDATE
        SET consumo = EXCLUDED.consumo,
            producao = EXCLUDED.producao,
            escolar = EXCLUDED.escolar;
        """, (row['uf'], row['municipio'], row['mes'], row['consumo'], row['producao'], row['escolar']))
    
    conn.commit()
    print("Dados inseridos com sucesso!")
    print("Dados armazenados no PostgreSQL com sucesso!")
except Exception as e:
    print(f"Erro ao armazenar dados: {e}")
finally:
    if cursor is not None:  # Fecha o cursor apenas se foi criado
        cursor.close()
    if 'conn' in locals():  # Fecha a conexão apenas se foi criada
        conn.close()
        print("Conexão fechada.")