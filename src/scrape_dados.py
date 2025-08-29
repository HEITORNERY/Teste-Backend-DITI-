import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

# Caminho para o ChromeDriver
CHROMEDRIVER_PATH = os.path.join(os.path.dirname(__file__), '../drivers/chromedriver.exe')

# Verifica se o ChromeDriver existe
if not os.path.exists(CHROMEDRIVER_PATH):
    raise FileNotFoundError(f"ChromeDriver não encontrado em {CHROMEDRIVER_PATH}. Mova-o para a pasta 'drivers'.")

# URLs atualizadas com &ag=m para todos os municípios
urls = [
    'https://aplicacoes.cidadania.gov.br/vis/data3/v.php?q[]=oNOhlMHqwGZsemeZ6au8srNekJavm7mj2ejJZmx4aWepanp%2BaGiJkWWdamOUqH1luL5ma6ptiLSYmcrGbtCen9DgiG%2BiqaGt3nSIwaya06Sc3bGYz%2Bmup1yulqfipbavqZLKgZfPXfb%2B4sKVXLiWrNpZsL2loMzOooplZB8lbffdr6qbolmyvKufvMioz7BTzeC5o1yVeY2ZYY6xrJrMzZTOrFzZ64iwuMRw&ag=m',
    'https://aplicacoes.cidadania.gov.br/vis/data3/v.php?q[]=oNOhlMHqwGZsemeZ6au8srNekJivm7mj2ejJZmx4bWepanp%2BaGiJkWWdamOUqH1luL5ma6pviLSYmcrGbtCen9DgiG%2BiqaGt3nSIwaya06Sc3bGYz%2Bmup1yulqfipbavqZLKgZfPXfb%2B4sKVXLiWrNpZvcCmkcwk2i3gon2jf%2FbmaPjb4K6ud1eSxdWlz6Sowu5tpKG0pFrGfaBuX2661qDfqZTB6nawrIOxtvV0&ag=m',
    'https://aplicacoes.cidadania.gov.br/vis/data3/v.php?q[]=oNOhlMHqwGZsemeZ6au8srNfh5Ovm7mj2ejJZmx5Z2epanp%2BaGiJkWWdamOUqH1luL5ma6tqiLSYmcrGbtCen9DgiG%2BiqaGt3nSIwayaetxUzayUyeDAl6FwdbCqan9%2FY12AgV6KoKK%2B57Knn61deu9qfoBnWYeKVOd4mb7nwJl3rpam7J6IiZ2Ow9SYpXim0ujJhbGpo67ina6ynE27xlOtpqbR4L%2BinbtVf%2BycvLqYn7zUU8%2Brp8%2FgtKmhu1VnmZ7Fs5qiGgj2DaxTsMSUVH%2BxqK7eq7uvqlCayqbeoqXL3MBUgbuYqeWav7OqTbzPp9yimtLgwFSsraGpmYaRoVdNf6KW36qoydyxo2XEpXX1tcmJ&ag=m'
]

# Configura o driver com opções para download
def init_driver(download_dir):
    options = webdriver.ChromeOptions()
    options.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    prefs = {"download.default_directory": download_dir, "download.prompt_for_download": False, "download.directory_upgrade": True}
    options.add_experimental_option("prefs", prefs)
    options.add_argument("--disable-gpu")  # Ajuda com estabilidade
    service = Service(executable_path=CHROMEDRIVER_PATH)
    return webdriver.Chrome(service=service, options=options)

# Função para aceitar cookies ou fechar modals
def fechar_modal_ou_cookies(driver):
    try:
        # Tenta fechar o modal janelaModalLayout
        modal = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//div[contains(@class, "janelaModalLayout")]'))
        )
        close_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, '//div[contains(@class, "janelaModalLayout")]//button[contains(@class, "close")] | //button[contains(text(), "Fechar")]'))
        )
        close_button.click()
        time.sleep(3)
        print("Modal fechado!")
    except:
        try:
            # Tenta aceitar cookies se o modal for um banner
            aceito_button = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(text(), "ACEITO")] | //button[contains(@id, "cookie-accept")] | //div[contains(@class, "cookie-banner")]//button'))
            )
            aceito_button.click()
            time.sleep(3)
            print("Cookies aceitos!")
        except Exception as e:
            print(f"Nenhum modal ou banner de cookies encontrado: {e}")

# Função para baixar e processar o CSV
def baixar_e_processar_csv(url, download_dir, tipo_programa, max_attempts=3):
    attempt = 0
    while attempt < max_attempts:
        try:
            driver = init_driver(download_dir)
            driver.set_page_load_timeout(90)  # Aumenta o tempo de carregamento
            driver.get(url)
            time.sleep(5)
            
            # Fecha modal ou aceita cookies
            fechar_modal_ou_cookies(driver)
            
            try:
                # Verifica se a página requer login
                if "Não é possível visualizar os dados" in driver.page_source:
                    print(f"Erro: Página requer login para {url}")
                    return pd.DataFrame()
                
                # Localiza e clica no botão "Baixar CSV"
                download_button = WebDriverWait(driver, 20).until(
                    EC.element_to_be_clickable((By.XPATH, '//span[contains(text(), "Baixar CSV")]/i[contains(@class, "fa-download")]//ancestor::button'))
                )
                download_button.click()
                time.sleep(20)  # Aguarda o download concluir
                
                # Encontra o arquivo CSV baixado
                downloaded_files = [f for f in os.listdir(download_dir) if f.endswith('.csv')]
                if downloaded_files:
                    csv_file = os.path.join(download_dir, max(downloaded_files, key=lambda x: os.path.getctime(os.path.join(download_dir, x))))
                    df = pd.read_csv(csv_file)
                    # Renomeia o arquivo para refletir o tipo de programa
                    new_file = os.path.join(download_dir, f'dados_fonte_{tipo_programa}.csv')
                    os.replace(csv_file, new_file)  # Usa replace para evitar sobrescrever
                    print(f"CSV baixado e renomeado para {new_file}")
                    return df
                else:
                    print(f"Erro: Nenhum arquivo CSV foi baixado (tentativa {attempt + 1})")
                    return pd.DataFrame()
            except Exception as e:
                print(f"Erro ao baixar CSV (tentativa {attempt + 1}): {e}")
                return pd.DataFrame()
        except Exception as e:
            print(f"Erro geral (tentativa {attempt + 1}): {e}")
            attempt += 1
            if attempt < max_attempts:
                time.sleep(3)
                continue
            return pd.DataFrame()
        finally:
            try:
                driver.quit()
            except:
                pass

# Executa para cada fonte
download_dir = os.path.join(os.path.dirname(__file__), 'data')  # Salva em src/data/
os.makedirs(download_dir, exist_ok=True)
tipos_programa = ['consumo', 'producao', 'escolar']
for i, url in enumerate(urls):
    df = baixar_e_processar_csv(url, download_dir, tipos_programa[i])
    if not df.empty:
        df.to_csv(os.path.join(download_dir, f'dados_fonte_{tipos_programa[i]}.csv'), index=False)

print("Extração completa!")