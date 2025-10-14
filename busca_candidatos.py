import pandas as pd
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

def conectar_ao_chrome_existente():
    options = Options()
    options.add_argument("--headless=new")
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    
    print("Conectando ao navegador Chrome em modo de depuração...")
    driver = webdriver.Chrome(options=options)
    print("Conexão bem-sucedida!")
    return driver

def extrair_dados_perfil(driver, url):
    print(f"\nAcessando perfil: {url}")
    driver.get(url)
    
    time.sleep(5) 

    dados_candidato = {
        'nome': 'Não encontrado',
        'sobre': 'Não encontrado',
        'experiencia': 'Não encontrada',
        'formacao': 'Não encontrada'
    }

    try:
        dados_candidato['nome'] = driver.find_element(By.TAG_NAME, "h1").text

        try:
            about_section_container = driver.find_element(By.ID, 'about').find_element(By.XPATH, './..')

            try:
                see_more_button = about_section_container.find_element(By.CSS_SELECTOR, 'button.inline-show-more-text__button')
                
                driver.execute_script("arguments[0].click();", see_more_button)
                time.sleep(1) 
            except NoSuchElementException:
                pass

            text_container = about_section_container.find_element(By.XPATH, ".//div[contains(@class, 'inline-show-more-text')]")
            full_text = text_container.text.strip()
            if full_text.startswith("Sobre\n"):
                full_text = full_text.replace("Sobre\n", "", 1)
            
            dados_candidato['sobre'] = full_text

        except NoSuchElementException:
            dados_candidato['sobre'] = 'Seção Sobre não encontrada ou vazia.'
            print("  - Seção 'Sobre' não encontrada.")

        try:
            experience_section = driver.find_element(By.ID, 'experience').find_element(By.XPATH, './..')
            cargos = experience_section.find_elements(By.XPATH, ".//span[@aria-hidden='true']")
            
            experiencias_formatadas = []
            for i in range(2, len(cargos), 3):
                if cargos[i].text:
                     experiencias_formatadas.append(cargos[i].text)
            dados_candidato['experiencia'] = " | ".join(experiencias_formatadas)

        except NoSuchElementException:
            print("  - Seção 'Experiência' não encontrada.")

        try:
            education_section = driver.find_element(By.ID, 'education').find_element(By.XPATH, './..')
            instituicoes = education_section.find_elements(By.XPATH, ".//span[@aria-hidden='true']")
            
            formacoes_formatadas = []
            for i in range(2, len(instituicoes), 3):
                 if instituicoes[i].text:
                    formacoes_formatadas.append(instituicoes[i].text)
            dados_candidato['formacao'] = " | ".join(formacoes_formatadas)

        except NoSuchElementException:
            print("  - Seção 'Formação acadêmica' não encontrada.")

    except Exception as e:
        print(f"  - Ocorreu um erro inesperado ao extrair dados: {e}")

    return dados_candidato


if __name__ == "__main__":
    CAMINHO_CSV = 'dataset\candidatos.csv'

    try:
        df_candidatos = pd.read_csv(CAMINHO_CSV, sep=';')
        urls = df_candidatos['url']
        
        driver = conectar_ao_chrome_existente()
        
        todos_os_dados = []

        for url in urls:
            if pd.notna(url): 
                dados = extrair_dados_perfil(driver, url)
                todos_os_dados.append(dados)
                print(f"Nome: {dados['nome']}")
                print(f"Experiência: {dados['experiencia'][:70]}...") 
                
                time.sleep(10)

        df_resultados = pd.DataFrame(todos_os_dados)
        df_resultados.to_csv('dados_extraidos.csv', index=False, sep=';', encoding='utf-8-sig')
        
        print("\nExtração finalizada! Dados salvos em 'dados_extraidos.csv'")

    except FileNotFoundError:
        print(f"Erro: Arquivo '{CAMINHO_CSV}' não encontrado.")
    except Exception as e:
        print(f"Ocorreu um erro geral: {e}")
    finally:
        if 'driver' in locals():
            print("\nScript finalizado. O navegador continua aberto.")