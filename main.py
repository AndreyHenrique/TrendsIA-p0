from src.config import carregar_config
from src.exceptions import AppError
from src.llm.llm_client import LlmClient
from src.ui import mensagens
from src.ui.menu import Menu

def main():
    try:
        config = carregar_config()
    except AppError as e:
        mensagens.erro(f"Erro de configuração: {e}")
        return
    
    llm_client = LlmClient(config)
    
    Menu(llm_client).gerar_menu()

if __name__ == "__main__":
    main()