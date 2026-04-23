import streamlit as st
import time
from playwright.sync_api import sync_playwright
import sys 
import os

# Garante que o Python encontre os módulos na mesma pasta do app.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# IMPORTAÇÕES CORRETAS (Sem o prefixo 'src.')
from core_automacao import (
    capturar_elemento_por_selecao, 
    executar_sequencia, 
    obter_browser_path
)
from logger import log_action

# ==========================================
# CONFIGURAÇÕES DA PÁGINA
# ==========================================
st.set_page_config(
    page_title="Assistente de Lances - CCO", 
    page_icon="🤖", 
    layout="wide"
)

st.title("🤖 Assistente de Lances - Análise e Automação")

# ==========================================
# GERENCIAMENTO DE ESTADO (O(1) Access Time)
# ==========================================
if 'passos_acao' not in st.session_state:
    st.session_state.passos_acao = []
if 'alvo_monitoramento' not in st.session_state:
    st.session_state.alvo_monitoramento = None
if 'valor_referencia' not in st.session_state:
    st.session_state.valor_referencia = None

# ==========================================
# SIDEBAR: CONFIGURAÇÕES GLOBAIS
# ==========================================
with st.sidebar:
    st.header("⚙️ Configurações Globais")
    
    user_name = st.text_input("Seu Nome para Log:", placeholder="Ex: Ana Beatriz")
    
    st.divider()
    
    st.subheader("Modo de Apresentação")
    modo_visual = st.checkbox(
        "👁️ Automação Visível (Modo Lento)", 
        value=True, 
        help="Abre o navegador e executa as ações em velocidade reduzida."
    )
    
    tempo_loop = st.number_input(
        "Intervalo de Checagem (seg):", 
        min_value=3, 
        value=10,
        help="Define o tempo de dormência (I/O Wait) entre as buscas no DOM."
    )

is_user_valid = (
    user_name.replace(" ", "").isalpha() and 
    len(user_name.replace(" ", "")) >= 3
)

if is_user_valid:
    # ==========================================
    # BLOCO 1: MONITORAMENTO
    # ==========================================
    st.header("🔍 1. Definir Alvo (Monitoramento)")
    st.write("Selecione o valor na página para o algoritmo realizar a busca dinâmica.")
    
    url_monitor = st.text_input("URL da página de leilão:", key="url_m")
    
    col_btn1, col_txt1 = st.columns([1, 2])
    with col_btn1:
        if st.button("🎯 Selecionar Valor na Tela") and url_monitor:
            st.info("Abrindo navegador... Selecione o preço com o mouse até ficar azul.")
            dados_alvo = capturar_elemento_por_selecao(url_monitor)
            if dados_alvo:
                st.session_state.alvo_monitoramento = dados_alvo
                log_action(user_name, f"Alvo definido: {dados_alvo['text_pattern']}")
                st.rerun()

    with col_txt1:
        if st.session_state.alvo_monitoramento:
            st.success(f"**Padrão Registrado:** `{st.session_state.alvo_monitoramento['text_pattern']}`")
        else:
            st.warning("Nenhum alvo definido ainda.")

    st.divider()

    # ==========================================
    # BLOCO 2: SEQUÊNCIA DE REAÇÃO 
    # ==========================================
    st.header("⚡ 2. Configurar Formulário de Reação")
    st.info("O robô preencherá estes campos automaticamente quando o preço mudar.")
    
    url_acao = st.text_input("Link do Google Forms / Site de Destino:", key="url_dest")

    col_btn_a, col_btn_b = st.columns(2)
    
    with col_btn_a:
        if st.button("🖱️ Mapear Botão (Clique)") and url_acao:
            res = capturar_elemento_por_selecao(url_acao)
            if res:
                st.session_state.passos_acao.append({
                    "tipo": "click", 
                    "xpath": res['css_hint'], 
                    "label": res['text_pattern']
                })
                st.rerun()

    with col_btn_b:
        if st.button("⌨️ Mapear Campo (Texto)") and url_acao:
            res = capturar_elemento_por_selecao(url_acao)
            if res:
                st.session_state.passos_acao.append({
                    "tipo": "type", 
                    "xpath": res['css_hint'], 
                    "texto": "Alerta: O preço mudou de [antigo] para [novo]!",
                    "label": "Campo de Entrada"
                })
                st.rerun()

    if st.session_state.passos_acao:
        st.subheader("📋 Roteiro de Automação (Fila FIFO)")
        for i, passo in enumerate(st.session_state.passos_acao):
            with st.expander(f"Passo {i+1}: {passo['tipo'].upper()} em ({passo['xpath']})"):
                if passo['tipo'] == 'type':
                    passo['texto'] = st.text_area(
                        "Conteúdo a injetar:", 
                        value=passo['texto'], 
                        key=f"txt_{i}"
                    )
                    st.caption("Variáveis dinâmicas: `[antigo]` e `[novo]`.")
                
                if st.button("Remover Passo", key=f"del_{i}"):
                    st.session_state.passos_acao.pop(i)
                    st.rerun()
        
        if st.button("🧪 Testar Sequência Uma Vez"):
            st.info("Iniciando injeção de teste...")
            executar_sequencia(
                url_acao, "R$ 0,00", "R$ 10,00", 
                st.session_state.passos_acao, user_name, modo_visual
            )

    st.divider()

    # ==========================================
    # BLOCO 3: EXECUÇÃO CONTÍNUA (COM DEADLOCK FIX)
    # ==========================================
    st.header("🔄 3. Controle de Monitoramento")
    monitorando = st.toggle("🚀 Ligar Assistente de Lances")

    if monitorando and st.session_state.alvo_monitoramento:
        with st.spinner("Analisando árvore do DOM em tempo real..."):
            try:
                # 1. Variáveis de controle de estado (Flags)
                acionar_reacao = False
                valor_antigo_capturado = ""
                valor_novo_capturado = ""

                # 2. Escopo isolado de Monitoramento
                with sync_playwright() as p:
                    browser = p.chromium.launch(
                        headless=not modo_visual, 
                        executable_path=obter_browser_path(),
                        slow_mo=(500 if modo_visual else 0)
                    )
                    page = browser.new_page()
                    page.goto(url_monitor, timeout=60000)
                    
                    xpath_alvo = st.session_state.alvo_monitoramento['xpath_exato']
                    elemento = page.locator(xpath_alvo)
                    
                    if elemento.count() > 0:
                        valor_atual = elemento.inner_text().strip()
                        
                        if st.session_state.valor_referencia is None:
                            st.session_state.valor_referencia = valor_atual
                            log_action(user_name, f"Base alocada: {valor_atual}")
                            st.info(f"Monitorando valor base: {valor_atual}")
                        
                        elif valor_atual != st.session_state.valor_referencia:
                            v_antigo = st.session_state.valor_referencia
                            log_action(user_name, f"Mutação Identificada: {v_antigo} -> {valor_atual}")
                            st.warning(f"Mudança de estado capturada: {v_antigo} para {valor_atual}")
                            
                            # Prepara as variáveis para a reação, mas NÃO executa aqui
                            acionar_reacao = True
                            valor_antigo_capturado = v_antigo
                            valor_novo_capturado = valor_atual
                            
                            st.session_state.valor_referencia = valor_atual
                        else:
                            st.success(f"Estado consistente. Valor atual: {valor_atual}")
                    
                    if modo_visual:
                        time.sleep(1.5)
                    
                    # FECHA O BROWSER AQUI! Libera o fluxo síncrono.
                    browser.close()

                # 3. Escopo isolado de Execução (Reação)
                if acionar_reacao and url_acao:
                    st.info("🔄 Alteração detectada! Iniciando injeção no formulário...")
                    executar_sequencia(
                        url_acao, valor_antigo_capturado, valor_novo_capturado, 
                        st.session_state.passos_acao, user_name, modo_visual
                    )

                # Polling do Streamlit
                time.sleep(tempo_loop)
                st.rerun()

            except Exception as e:
                st.error(f"Exceção de I/O tratada: {e}")
                log_action(user_name, f"FALHA RECUPERÁVEL: {str(e)}")
                time.sleep(tempo_loop)
                st.rerun()
                
    elif monitorando:
        st.warning("É estritamente necessário configurar o Alvo (Bloco 1) e as Ações (Bloco 2).")

else:
    if user_name:
        st.error("Violação de Restrição: O nome deve conter pelo menos 3 caracteres alfabéticos.")
    st.info("Aguardando credenciais do usuário para inicialização do Kernel.")