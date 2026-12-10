from src.config import carregar_config
from src.exceptions import AppError
from src.llm.llm_client import LlmClient
from src.ui import mensagens
from src.ui.menu import Menu
from src.logs import configurar_logs

def main():
    try:
        config = carregar_config()
        configurar_logs(config.logs.nivel)
    except AppError as e:
        mensagens.erro(f"Erro de configuração: {e}")
        return
    except KeyboardInterrupt as e:
        mensagens.aviso("Programa encerrado.")
        return
    
    llm_client = LlmClient(config)
    
    Menu(llm_client).gerar_menu()

if __name__ == "__main__":
    main()