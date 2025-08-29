# Desafio DITI: Web Scraping, Harmonização de Dados e Armazenamento no PostgreSQL

## Descrição do Projeto
Este projeto resolve o Desafio DITI, que consiste em:
- Realizar web scraping de três fontes de dados do Programa Cisternas (Água para Consumo, Produção e Escolar).
- Harmonizar os dados extraídos em um esquema único.
- Armazenar os dados harmonizados em um banco de dados PostgreSQL.

O esquema final inclui as colunas: `uf`, `municipio`, `mes`, `consumo`, `producao`, `escolar`.

## Estrutura de Pastas
- `src/`: Contém os scripts Python e a pasta `data` com os CSVs gerados.
  - `scrape_dados_com_login.py`: Realiza o scraping e download dos CSVs para `src/data/`.
  - `harmonizar_dados.py`: Harmoniza os CSVs baixados, renomeando-os automaticamente para `dados_fonte_consumo.csv`, `dados_fonte_producao.csv` e `dados_fonte_escolar.csv` se necessário, e gera `dados_harmonizados.csv`.
  - `armazenar_dados.py`: Armazena os dados harmonizados no PostgreSQL.
  - `data/`: Pasta dentro de `src/` onde os CSVs (ex.: `dados_fonte_consumo.csv`) e o arquivo harmonizado (`dados_harmonizados.csv`) são salvos (não incluídos no repositório).
- `drivers/`: Pasta para o ChromeDriver (não incluída no repositório).
- `.gitignore`: Arquivo para ignorar arquivos sensíveis e gerados.
- `README.md`: Este arquivo.
- `requirements.txt` (opcional): Lista de dependências (gerada com `pip freeze > requirements.txt`).

## Requisitos
- **Python 3.8+**.
- **PostgreSQL**: Instale e crie o banco `desafio_diti` com um usuário (ex.: `postgres`) e senha.
- **ChromeDriver**: Baixe uma versão compatível com seu Chrome em [chromedriver.chromium.org](https://chromedriver.chromium.org/downloads) e coloque em `drivers/`.
- **Acesso às URLs**: Requer autenticação nas URLs fornecidas; ajuste as credenciais no `scrape_dados_com_login.py` se necessário.

## Como Executar
1. **Clone o repositório**:
```bash
git clone https://github.com/HEITORNERY/Teste-Backend-DITI-.git
cd Teste-Backend-DITI
```

2. **Crie e ative um ambiente virtual** (opcional, mas recomendado):
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Instale as dependências**:
```bash
pip install requests beautifulsoup4 pandas psycopg2-binary selenium
```

4. **Execute o scraping**:
```bash
python src/scrape_dados.py
```
- Baixa os CSVs para `src/data/`.

5. **Execute a harmonização**:
```bash
python src/armazenar_dados.py
```
- Gera `src/data/dados_harmonizados.csv`.

6. **Execute o armazenamento**:
```bash
python src/armazenar_dados.py
```
- Armazena os dados no PostgreSQL. Ajuste a senha em password no script para a senha do PostgreSQL da sua máquina.

7. **Verifique os dados**:
- No pgAdmin, conecte-se ao banco `desafio_diti` e execute:
```bash
SELECT * FROM cisternas LIMIT 10;
```

## Observações
- O scraping usa Selenium e ChromeDriver; ajuste os seletores ou o caminho do driver se necessário.
- As URLs requerem login; substitua as credenciais no `scrape_dados_com_login.py` se aplicável.
- Os CSVs são renomeados automaticamente durante a harmonização se os nomes originais forem genéricos.
- Para testes, os dados são salvos localmente em `src/data/`.

## Contato
Para dúvidas ou suporte, entre em contato em [joseheitorneryviana@gamil.com].