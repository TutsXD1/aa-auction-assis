import os
import pytest
from unittest.mock import patch
from src.logger import log_action, setup_logger

def test_setup_logger_cria_diretorio():
    """Valida se o diretório de logs é criado caso não exista (Idempotência)."""
    with patch('os.path.exists', return_value=False), \
         patch('os.makedirs') as mock_makedirs:
        
        setup_logger()
        mock_makedirs.assert_called_once_with('logs')

@patch('src.logger.logging.info') # Intercepta direto na fonte
def test_log_action_formato_correto(mock_logging_info):
    """Valida se a string formatada entra corretamente no buffer do logger em O(1)."""
    user = "Aluno Teste"
    action = "Iniciou o monitoramento"
    
    log_action(user, action)
    
    # Verifica se a chamada de I/O recebeu a string já processada corretamente
    mock_logging_info.assert_called_once_with(f"Usuário: {user} | {action}")