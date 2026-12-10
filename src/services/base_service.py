# src/services/base_service.py
import logging
from abc import ABC, abstractmethod
from src.repositories.arquivo_repository import carregar, salvar
from src.llm.llm_client import LlmClient


class SecaoService(ABC):
    nome: str  # nome do arquivo no repositório: "perfil", "tarefas", "plano"
    titulo: str
    empty_msg: str
    create_msg: str
    use_create_msg: bool = True
    update_msg: str = "Digite o que você gostaria de modificar:"
    data: str
    evento_criado: str    # ex.: "perfil gerado"
    evento_editado: str   # ex.: "perfil atualizado"
    
    def __init__(self, llm_client: LlmClient):
        self.llm = llm_client
        self.data = None
    
    @property
    @abstractmethod
    def prompt_criar(self) -> str: ...

    @property
    @abstractmethod
    def prompt_editar(self) -> str: ...

    # Obtém o conteúdo do serviço 
    def obter(self) -> str | None:
        if self.data is None:
            self.data = carregar(self.nome)
            
        return self.data

    # Cria conteúdo para o serviço
    def criar(self, entrada: str = "") -> str:
        resposta = self._gerar(entrada, self.prompt_criar)
        logging.getLogger(type(self).__module__).info(self.evento_criado)
        return resposta

    # Edita o conteúdo para o serviço
    def editar(self, pedido: str) -> str:
        resposta = self._gerar(pedido, self.prompt_editar)
        logging.getLogger(type(self).__module__).info(self.evento_editado)
        return resposta
    
    # Gera o conteúdo com a IA
    def _gerar(self, mensagem: str, prompt: str) -> str:
        resposta = self.llm.chamar_llm(message=mensagem, system_instruction=prompt)
        salvar(self.nome, resposta)
        self.data = resposta
        return resposta
    
    # getters
    def get_opcoes(self) -> list:
        return ["Editar" if self.data else "Criar"]
    
    def get_create_msg(self) -> str:
        return self.create_msg

    def get_update_msg(self) -> str:
        return self.update_msg
    