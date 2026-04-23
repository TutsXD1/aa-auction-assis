import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Fix de rota para o Pytest enxergar o pacote src
caminho_src = os.path.abspath(os.path.join(os.path.dirname(__file__), '../src'))
if caminho_src not in sys.path:
    sys.path.insert(0, caminho_src)

from src.core_automacao import obter_browser_path, executar_sequencia

def test_obter_browser_path_macos():
    """Valida o mapeamento do binário no macOS."""
    with patch.object(sys, 'platform', 'darwin'):
        caminho = obter_browser_path()
        assert caminho == '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'

def test_obter_browser_path_outro_os():
    """Valida fallback se não for macOS."""
    with patch.object(sys, 'platform', 'win32'):
        assert obter_browser_path() is None

@patch('src.core_automacao.sync_playwright')
def test_executar_sequencia_lista_vazia(mock_pw):
    """Fail-Fast: Deve retornar falso em O(1) se a lista de passos for vazia."""
    resultado = executar_sequencia("http://teste.com", "R$ 1", "R$ 2", [], "User", False)
    assert resultado is False
    assert not mock_pw.called

@patch('src.core_automacao.log_action')
@patch('src.core_automacao.sync_playwright')
def test_executar_sequencia_com_passos(mock_pw, mock_log):
    """
    Simula a injeção do Playwright sem abrir o navegador real.
    Valida a complexidade O(P) suportando múltiplas arquiteturas de Contexto.
    """
    mock_browser = MagicMock()
    mock_page = MagicMock()
    
    # SETUP BLINDADO: Mapeia as duas arquiteturas possíveis para o mesmo mock_page
    # (Funciona tanto se o seu código usa context.new_page() quanto browser.new_page())
    mock_pw.return_value.__enter__.return_value.chromium.launch.return_value = mock_browser
    mock_browser.new_context.return_value.new_page.return_value = mock_page
    mock_browser.new_page.return_value = mock_page

    passos_mock = [
        {'tipo': 'click', 'xpath': '//button[@id="comprar"]', 'css_hint': '#comprar'},
        {'tipo': 'type', 'xpath': '//input[@name="valor"]', 'css_hint': '.valor', 'texto': 'Foi de [antigo] para [novo]'}
    ]

    # Execução
    resultado = executar_sequencia(
        "http://teste.com", "R$ 10", "R$ 20", passos_mock, "Aluno Teste", False
    )

    # Verifica se a função foi até o fim
    assert resultado is True
    
    # ASSERTIONS FLEXÍVEIS: Verifica se chamou, independente de args secundários (timeout, etc)
    assert mock_page.goto.call_count >= 1
    assert mock_page.goto.call_args[0][0] == "http://teste.com"
    
    # Garante que os métodos vitais do DOM foram acionados
    assert mock_page.click.call_count == 1
    assert mock_page.fill.call_count == 1
    
    # Verifica o encerramento do processo e do log
    mock_browser.close.assert_called_once()
    mock_log.assert_called_once()