import logging
import os

def setup_logger():
    """
    Inicializa a configuração global de logs.
    Garante a criação do diretório de forma idempotente (O(1) no file system).
    """
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f"{log_dir}/sistema.log", encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

# Executa a configuração no momento do import (padrão Singleton implícito)
setup_logger()

def log_action(user: str, action: str):
    """
    Registra uma ação associada a um usuário.
    Complexidade: O(1) para escrita no buffer de I/O.
    """
    mensagem = f"Usuário: {user} | {action}"
    logging.info(mensagem)