# Avaliador de Perfis Linkedin

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.3x-FF4B4B?logo=streamlit)](https://streamlit.io)
[![Selenium](https://img.shields.io/badge/Selenium-4.x-green?logo=selenium)](https://www.selenium.dev/)
[![Gemini AI](https://img.shields.io/badge/Gemini_AI-blueviolet?logo=google)](https://aistudio.google.com/)

Aplicação web para cadastro de vagas e análise de aderência de candidatos via IA (Google Gemini). A coleta de dados do LinkedIn é feita separadamente por um script Python que gera o arquivo .csv usado na análise.


## Telas da Aplicação

| Aba de Cadastro de Vaga | Aba de Análise e Ranking |
| :---: | :---: |
| <img width="1915" height="1027" alt="image" src="https://github.com/user-attachments/assets/99c2d3a2-0860-4cc6-8fce-c4f6b9d73d3d" /> | <img width="1915" height="1024" alt="image" src="https://github.com/user-attachments/assets/92734cb6-a01c-480a-8794-c58f28a0b412" /> |
| *Formulário para criar/editar o `vaga.json`.* | *Exibição dos Top 5 melhores e piores perfis após análise da IA.* |


## Funcionalidades

- **Frontend Interativo:** Interface web (Streamlit) com duas abas:
  - **Formulário de Vaga:** Cadastra, edita e salva os requisitos da vaga (`vaga.json`).
  - **Ranking de Candidatos:** Dispara a análise e exibe os resultados.
- **Extração de Dados (Scraping):** Script `busca_candidatos.py` que usa Selenium para:
  - Conectar-se a um navegador Chrome logado no LinkedIn.
  - Visitar perfis da lista (`candidatos.csv`).
  - Extrair informações (nome, experiência, formação etc.) e salvar em `dados_extraidos.csv`.
- **Análise com IA (Backend):**
  - Lê `vaga.json` e `dados_extraidos.csv`.
  - Envia os dados para a **API do Google Gemini**.
  - Recebe pontuação (0–100) e justificativa para cada candidato.
- **Rankings Automatizados:** Exibe os **Top 5 mais aderentes** e **Top 5 menos aderentes** com base na pontuação.
  

## Tecnologias Utilizadas

- **Python 3.10+**
- **Streamlit** — Interface web
- **Selenium** — Automação e scraping
- **Pandas** — Manipulação de dados
- **Google Generative AI (Gemini)** — Análise inteligente dos perfis
- **Python-Dotenv** — Gerenciamento de variáveis de ambiente


## Instalação e Configuração

### 1. Pré-requisitos

- **Python 3.10+**
- **Google Chrome**
- **ChromeDriver** compatível com sua versão do Chrome  
   [Baixe aqui](https://googlechromelabs.github.io/chrome-for-testing/)  
  Descompacte e coloque o `chromedriver.exe` na pasta do projeto.


### 2. Clone o Repositório

```bash
git clone https://github.com/GustavoStorch/avalia_linkedin.git
cd nome-do-projeto
```

### 3. Crie um Ambiente Virtual

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate
```


### 4. Instale as Dependências

```bash
pip install -r requirements.txt
```


### 5. Configure as Variáveis de Ambiente

Crie um arquivo .env na raiz do projeto:

```bash
GOOGLE_API_KEY=sua-chave-secreta-do-google-ai-studio-aqui
```


### 6. Ative a API do Gemini

Sua chave precisa ter a "Generative Language API" ativada no Google Cloud.
Se aparecer o erro 403 SERVICE_DISABLED, ative a API através do link exibido no erro.


## Como Executar a Aplicação
O Projeto roda em 3 Etapas:


### Etapa 1: Iniciar o Chrome em Modo de Depuração

Execute no PowerShell (Necessário ajustar o caminho conforme configuração local da máquina):

```bash
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\ChromeDebug"
```
Uma nova janela do Chrome será aberta. Faça o login no LinkedIn nela e mantenha-a aberta.


### Etapa 2: Executar o Script de Busca de Dados/Perfis

Com o Chrome da etapa anterior aberto:

```bash
python .\busca_candidatos.py
```
O script visitará os perfis da lista candidatos.csv e criará o arquivo dados_extraidos.csv.


### Etapa 3: Iniciar a Aplicação Web (Streamlit)

```bash
streamlit run app.py
```
Acesse http://localhost:8501

- "Cadastrar Vaga” e salve os dados da vaga.
- "Analisar e Ver Ranking” e clique em “Iniciar Análise dos Candidatos”.

