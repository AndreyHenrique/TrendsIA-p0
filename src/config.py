import os
import yaml 

from typing import Tuple 
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

from src.exceptions import UrlAusenteError, CredencialAusenteError, ConfigError

@dataclass(frozen=True)
class Geracao:
    temperature: float = 0.4
    maxOutputTokens: int = 2048
    topP: float = 0.95

@dataclass(frozen=True)
class Requisicao: 
    timeout: float = 60

@dataclass(frozen=True)
class Config:
    url: str 
    api_key: str
    geracao: Geracao
    requisicao: Requisicao
    
    
def _carregar_env():
    load_dotenv()
    
    base_url = os.getenv("GEMINI_URL")
    if not base_url:
        raise UrlAusenteError("GEMINI_URL não definida. Configure-a no arquivo .env.")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key: 
        raise CredencialAusenteError("GEMINI_API_KEY não definida. Configure-a no arquivo .env.")
    
    return base_url, api_key

def _carregar_yaml() -> Tuple[Geracao, Requisicao]:
    caminho = Path(__file__).resolve().parents[1] / "config.yaml"
    if not caminho.exists():
        # Instância classes com dados padronizados
        return Geracao(), Requisicao()
    
    try:
        dados = yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}
    except OSError as e:
        raise ConfigError("Não foi possível ler o config.yaml.") from e
    except yaml.YAMLError as e:
        raise ConfigError("O config.yaml tem um erro de sintaxe.") from e
    
    _valida_yaml(dados)
    
    try:
        geracao = Geracao(**dados["geracao"])
        requisicao = Requisicao(**dados["requisicao"])
    except TypeError as e:
        raise ConfigError("Parâmetros Inválidos no config.yaml.") from e
    
    return geracao, requisicao
    

def _valida_yaml(dados):
    if not isinstance(dados, dict):
        raise ConfigError("O config.yaml deve conter as seções 'geracao' e 'requisicao'.")
    if not dados.get("geracao", None):
        raise ConfigError("As configurações de 'geracao' devem estar preenchidas.")
    if not dados.get("requisicao", None):
        raise ConfigError("As configurações de 'requisicao' devem estar preenchidas.")

    PERMITIDAS = {"geracao": {"temperature", "maxOutputTokens", "topP"},
              "requisicao": {"timeout"}}
    
    # Para cada secao do yaml, verifica se existe algo a mais lá.
    for secao, chaves in PERMITIDAS.items():
        extras = set(dados[secao]) - chaves
        if extras:
                raise ConfigError(f"Parâmetros não permitidos em '{secao}': {', '.join(extras)}")
            
    # Válida se são numeros 
    for secao in PERMITIDAS:
        for chave, valor in dados[secao].items():
            if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                raise ConfigError(f"'{secao}.{chave}' deve ser um número.")

def carregar_config():
    url, chave = _carregar_env()
    data_geracao, data_requisicao = _carregar_yaml()
    
    return Config(
        url=url, 
        api_key=chave,
        geracao=data_geracao,
        requisicao=data_requisicao
    )
