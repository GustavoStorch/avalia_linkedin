import pandas as pd
import json
import os
import time
import google.generativeai as genai
import streamlit as st
from google.api_core.exceptions import ResourceExhausted
from dotenv import load_dotenv

st.set_page_config(
    page_title="Avaliador de Perfis Linkedin",
    layout="wide"
)

@st.cache_resource  
def configurar_ia():
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("Erro: A variável de ambiente GOOGLE_API_KEY não foi definida. Crie um arquivo .env com a chave.")
        return None
        
    genai.configure(api_key=api_key)
    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
    ]
    
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            safety_settings=safety_settings
        )
        return model
    except Exception as e:
        st.error(f"Erro ao configurar o modelo de IA: {e}")
        return None

def carregar_dados_vaga():
    if os.path.exists('vaga.json'):
        with open('vaga.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return {} 

def carregar_candidatos():
    try:
        candidatos_df = pd.read_csv('dados_extraidos.csv', sep=';')
        return candidatos_df
    except FileNotFoundError:
        st.error("Erro: Arquivo 'dados_extraidos.csv' não encontrado.")
        return None

def gerar_prompt_analise(candidato, vaga):
    vaga_texto = json.dumps(vaga, indent=2, ensure_ascii=False)
    candidato_texto = candidato.to_string()

    return f"""
    Aja como um recrutador técnico (Tech Recruiter) sênior e analítico.
    Sua tarefa é analisar um perfil de candidato (extraído de forma bruta) 
    em relação a uma vaga de emprego específica.

    **--- VAGA DE EMPREGO ---**
    {vaga_texto}

    **--- PERFIL DO CANDIDATO (Dados Brutos) ---**
    {candidato_texto}

    **--- SUA TAREFA ---**
    Analise o perfil do candidato em relação aos requisitos da vaga e retorne 
    APENAS um objeto JSON válido, sem nenhum texto antes ou depois.
    O JSON deve conter os seguintes campos:
    1. "nome": O nome do candidato.
    2. "score": Um número inteiro de 0 a 100.
    3. "justificativa": Um parágrafo curto (2-3 frases) explicando a pontuação.

    **RESPONDA APENAS COM O JSON:**
    """

def analisar_perfil_com_ia(model, candidato, vaga):
    prompt = gerar_prompt_analise(candidato, vaga)
    
    try:
        response = model.generate_content(prompt)
        json_text = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(json_text)
        
    except json.JSONDecodeError:
        return {"nome": candidato['nome'], "score": 0, "justificativa": f"Erro na análise: Resposta não foi JSON. {response.text}"}
    except ResourceExhausted:
        st.warning("Limite de requisições da API atingido. Aguardando 60 segundos...")
        time.sleep(60)
        return analisar_perfil_com_ia(model, candidato, vaga)
    except Exception as e:
        return {"nome": candidato['nome'], "score": 0, "justificativa": f"Erro inesperado: {e}"}

def executar_analise_completa(model, vaga, df_candidatos):
    resultados_analise = []
    
    progress_bar = st.progress(0, text="Analisando perfis...")
    total_candidatos = len(df_candidatos)

    for index, candidato in df_candidatos.iterrows():
        candidato_dict = candidato.to_dict()
        
        resultado = analisar_perfil_com_ia(model, candidato, vaga)
        
        resultado['url'] = candidato.get('url', 'Não encontrada')
        
        resultados_analise.append(resultado)
        
        time.sleep(2)
        
        progress_bar.progress((index + 1) / total_candidatos, text=f"Processando perfil: {candidato['nome']}")
    
    progress_bar.empty() 
    
    return sorted(resultados_analise, key=lambda x: x['score'], reverse=True)


st.title("Avaliador de Perfis Linkedin")
st.write("Um aplicativo para gerenciar vagas e classificar candidatos do LinkedIn")

model = configurar_ia()
vaga_existente = carregar_dados_vaga()

tab1, tab2 = st.tabs(["1 - Cadastrar Vaga", "2 - Analisar e Ver Ranking"])

with tab1:
    st.header("Formulário da Vaga")
    st.write("Preencha os dados da vaga e salve. O arquivo `vaga.json` será criado ou atualizado.")

    with st.form(key="vaga_form"):
        titulo = st.text_input("Título da Vaga", value=vaga_existente.get("titulo", ""))
        grau_escolaridade = st.text_input("Grau de Escolaridade", value=vaga_existente.get("grau_escolaridade", ""))
        tempo_experiencia = st.text_input("Tempo de Experiência Requerido", value=vaga_existente.get("tempo_experiencia", ""))
        
        obrigatorios_str = st.text_area("Conhecimentos Obrigatórios (um por linha)", 
                                        value="\n".join(vaga_existente.get("conhecimentos_obrigatorios", [])))
        desejados_str = st.text_area("Conhecimentos Desejados (um por linha)", 
                                     value="\n".join(vaga_existente.get("conhecimentos_desejados", [])))
        
        observacoes = st.text_area("Outras Observações", value=vaga_existente.get("observacoes", ""))

        submit_button = st.form_submit_button(label="Salvar Vaga")

    if submit_button:
        nova_vaga = {
            "titulo": titulo,
            "grau_escolaridade": grau_escolaridade,
            "conhecimentos_obrigatorios": [item.strip() for item in obrigatorios_str.split('\n') if item.strip()],
            "conhecimentos_desejados": [item.strip() for item in desejados_str.split('\n') if item.strip()],
            "tempo_experiencia": tempo_experiencia,
            "observacoes": observacoes
        }
        
        with open('vaga.json', 'w', encoding='utf-8') as f:
            json.dump(nova_vaga, f, indent=4, ensure_ascii=False)
        
        st.success("Vaga salva com sucesso no arquivo `vaga.json`!")
        st.json(nova_vaga) 

with tab2:
    st.header("Ranking de Candidatos")

    if not vaga_existente:
        st.warning("Nenhuma vaga encontrada. Por favor, cadastre uma vaga na Aba 1 primeiro.")
    elif model is None:
        st.error("O modelo de IA não pôde ser carregado. Verifique sua chave de API no .env")
    else:
        st.info(f"**Vaga Carregada:** {vaga_existente.get('titulo', 'Sem título')}")
        
        if st.button("Iniciar Análise dos Candidatos"):
            df_candidatos = carregar_candidatos()
            
            if df_candidatos is not None:
                st.write(f"Analisando {len(df_candidatos)} perfis. Isso pode levar alguns minutos...")
                
                resultados_ordenados = executar_analise_completa(model, vaga_existente, df_candidatos)
                st.session_state['resultados'] = resultados_ordenados 
                st.success("Análise concluída com sucesso!")
            else:
                st.error("Não foi possível carregar os candidatos. Verifique o arquivo `dados_extraidos.csv`.")

    if 'resultados' in st.session_state:
        resultados = st.session_state['resultados']
        
        st.subheader("TOP 5 PERFIS MAIS ADERENTES")
        if not resultados:
            st.write("Nenhum resultado para exibir.")
        else:
            for i, candidato in enumerate(resultados[:5], start=1):
                with st.expander(f"**{i}º Lugar: {candidato['nome']} ({candidato['score']}%)**"):
                    st.write(f"**Justificativa da IA:** {candidato['justificativa']}")
                    st.write(f"**Perfil:** {candidato['url']}")
            
            st.subheader("TOP 5 PERFIS MENOS ADERENTES")
            for i, candidato in enumerate(resultados[-5:][::-1], start=1):
                with st.expander(f"**{i}º Lugar (Menos Aderente): {candidato['nome']} ({candidato['score']}%)**"):
                    st.write(f"**Justificativa da IA:** {candidato['justificativa']}")
                    st.write(f"**Perfil:** {candidato['url']}")