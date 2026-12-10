import logging
import time

import httpx 

from dataclasses import asdict

from src.exceptions import (
    UrlInvalidaError, CredencialInvalidaError, TimeoutLlmError,
    ServicoIndisponivelError, FalhaComunicacaoError, RespostaInesperadaError, AppError
    )
from src.config import Config

logger = logging.getLogger(__name__)

class LlmClient:
    
    def __init__(self, config: Config):
        self.url = config.url
        self.api_key = config.api_key
        self.geracao = config.geracao
        self.requisicao = config.requisicao

    def enviar(self, message, system_instruction):
        try:
            resultado = httpx.post(
                self.url,
                headers={
                    'X-goog-api-key' : self.api_key
                },
                json={
                    "system_instruction" : {"parts": [{"text": system_instruction}]},
                    "generationConfig" : asdict(self.geracao), # de dataclass para dict
                    "contents" : [
                        {
                            "parts" : [
                                {
                                    "text" : message
                                }
                            ]
                        }
                    ]
                },
                timeout=self.requisicao.timeout
            )
        except (httpx.UnsupportedProtocol, httpx.InvalidURL) as e:
            raise UrlInvalidaError("GEMINI_URL inválida. Verifique-a no arquivo .env.") from e
        except httpx.TimeoutException as e: 
            raise TimeoutLlmError("O modelo demorou demais para responder. Tente novamente.") from e
        except httpx.RequestError as e:
            raise FalhaComunicacaoError("Não foi possível conectar ao serviço. Verifique sua internet.") from e
        
        return resultado

    def verificar_status(self, resp: httpx.Response) -> None:
        status = resp.status_code
        if resp.is_success: return 
        
        try:
            mensagem_error = resp.json().get("error", {}).get("message", "")
        except ValueError:
            mensagem_error =  "" 
        
        if status in (401, 403) or (status == 400 and "API key" in mensagem_error):
            raise CredencialInvalidaError("Chave de API inválida. Verifique a GEMINI_API_KEY no .env.")
        if status == 404:
            raise UrlInvalidaError("Modelo não encontrado. Confira o nome do modelo na GEMINI_URL.")
        if status == 429:
            raise ServicoIndisponivelError("Limite de uso da API atingido. Aguarde um pouco e tente novamente.")
        if status >= 500:
            raise ServicoIndisponivelError(f"O serviço está indisponível no momento ({status}). Tente novamente.")

        raise RespostaInesperadaError(f"O serviço recusou a requisição ({status}).")

    def prepara_resposta_usuario(self, resp: httpx.Response):
        
        # Valida json da respsota 
        try:
            dados = resp.json()
        except ValueError as e:
            raise RespostaInesperadaError("O serviço retornou uma resposta ilegível.") from e  
        
        # Válida formato da resposta
        try:
            candidato = dados["candidates"][0]
            resposta = "".join(
                p["text"] for p in candidato["content"]["parts"]
            )
        except (KeyError, IndexError, TypeError) as e:
            raise RespostaInesperadaError("O modelo retornou uma resposta em formato inesperado.") from e

        if not resposta.strip():
            raise RespostaInesperadaError("O modelo retornou uma resposta vazia.") 

        return resposta

    def chamar_llm(self, message: str, system_instruction: str = ""):
        logger.info("Chamada ao LLM iniciada | entrada=%d caracteres", len(message))
        inicio = time.perf_counter()

        try:
            resp = self.enviar(message, system_instruction)
            self.verificar_status(resp=resp)
            resposta = self.prepara_resposta_usuario(resp)
        except AppError as e:
            latencia = time.perf_counter() - inicio
            logger.error("Chamada ao LLM falhou | erro=%s | latencia=%.2fs", type(e).__name__, latencia)
            raise 
        except Exception:
            latencia = time.perf_counter() - inicio
            logger.exception("Erro inesperado na chamada ao LLM | latencia=%.2fs", latencia)
            raise 

        latencia = time.perf_counter() - inicio
        logger.info(
            "Chamada ao LLM concluída | status=%d | resposta=%d caracteres | latencia=%.2fs",
            resp.status_code, len(resposta), latencia,
        )
        return resposta
