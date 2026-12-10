# tests/test_llm_client.py
import httpx
import pytest

from src.config import Config, Geracao, Requisicao, Logs
from src.exceptions import CredencialInvalidaError
from src.llm.llm_client import LlmClient

CHAVE_TESTE = "chave-de-teste-123"


def test_credencial_invalida_gera_erro_amigavel_sem_expor_chave(monkeypatch):
    # Arrange: config falsa e API simulada respondendo "chave inválida"
    config = Config(
        url="https://exemplo.invalido/v1/models/m:generateContent",
        api_key=CHAVE_TESTE,
        geracao=Geracao(),
        requisicao=Requisicao(),
        logs=Logs(),
    )

    def post_falso(url, **kwargs):
        return httpx.Response(
            400,
            json={"error": {"code": 400, "message": "API key not valid."}},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr("src.llm.llm_client.httpx.post", post_falso)

    # Act + Assert
    with pytest.raises(CredencialInvalidaError) as exc:
        LlmClient(config).chamar_llm("minhas tarefas")

    assert CHAVE_TESTE not in str(exc.value)