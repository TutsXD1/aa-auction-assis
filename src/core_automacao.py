from playwright.sync_api import sync_playwright
import time
import sys

from logger import log_action

def obter_browser_path():
    """Retorna o path do Brave no macOS."""
    return '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser' if sys.platform == 'darwin' else None

def capturar_elemento_por_selecao(url: str):
    """
    Captura metadados do elemento via mouseup.
    Implementa um algoritmo de travessia ascendente (Bottom-Up) para gerar o XPath exato.
    """
    dados_capturados = None
    js_script = """
    () => {
        window.capturedElementData = null;
        
        // Algoritmo de geração de XPath Absoluto O(D)
        const getExactXPath = (el) => {
            if (!el || el.nodeType !== 1) return '';
            if (el.id) return `//*[@id="${el.id}"]`;
            let path = [];
            while (el && el.nodeType === Node.ELEMENT_NODE) {
                let index = 1;
                for (let sibling = el.previousElementSibling; sibling; sibling = sibling.previousElementSibling) {
                    if (sibling.nodeName === el.nodeName) index++;
                }
                let tagName = el.nodeName.toLowerCase();
                let pathIndex = (index > 1 ? `[${index}]` : '');
                path.unshift(`${tagName}${pathIndex}`);
                el = el.parentNode;
            }
            return `//${path.join('/')}`;
        };

        document.addEventListener('mouseup', (e) => {
            const selection = window.getSelection();
            const selectedText = selection.toString().trim();
            const element = e.target;

            const isInput = ['INPUT', 'TEXTAREA'].includes(element.tagName) || element.getAttribute('role') === 'textbox';
            const isButton = ['BUTTON'].includes(element.tagName) || element.getAttribute('role') === 'button';

            let baseSelector = element.tagName.toLowerCase();
            if (element.className && typeof element.className === 'string') {
                baseSelector += `.${element.className.split(' ')[0]}`;
            }
            
            window.capturedElementData = {
                'text_pattern': selectedText || element.innerText.substring(0, 20),
                'css_hint': baseSelector,
                'xpath_exato': getExactXPath(element), // NOVO: Caminho determinístico
                'tag': element.tagName.toLowerCase(),
                'tipo_alvo': isInput ? 'input' : (isButton ? 'button' : 'texto')
            };
            
            element.style.outline = '3px solid #00ff00'; 
            element.style.backgroundColor = 'rgba(0, 255, 0, 0.3)';
        }, {once: true});
    }
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, executable_path=obter_browser_path())
        page = browser.new_page()
        try:
            page.goto(url, timeout=60000)
            page.evaluate(js_script)
            while not dados_capturados:
                dados_capturados = page.evaluate("window.capturedElementData")
                time.sleep(0.2)
        finally:
            browser.close()
    return dados_capturados

def executar_sequencia(url_acao: str, v_antigo: str, v_novo: str, passos: list, user_name: str, modo_visual: bool):
    """
    Executa a reação em cadeia.
    Analise Big O: O(P * S) onde P é o número de passos e S o tempo de busca do seletor.
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=not modo_visual, 
                                      executable_path=obter_browser_path(),
                                      slow_mo=(800 if modo_visual else 0))
            page = browser.new_page()
            page.goto(url_acao, wait_until="networkidle")

            for passo in passos:
                selector = passo['xpath']
                page.wait_for_selector(selector, state="visible", timeout=10000)
                
                if passo['tipo'] == 'click':
                    page.click(selector)
                elif passo['tipo'] == 'type':
                    texto = passo['texto'].replace("[antigo]", str(v_antigo)).replace("[novo]", str(v_novo))
                    page.fill(selector, texto)
                    # Trigger manual de eventos para Forms dinâmicos
                    page.press(selector, "Enter")
            
            if modo_visual: time.sleep(2)
            browser.close()
            log_action(user_name, f"Sucesso: Sequência executada em {url_acao}")
            return True
    except Exception as e:
        log_action(user_name, f"ERRO na sequência: {str(e)}")
        return False