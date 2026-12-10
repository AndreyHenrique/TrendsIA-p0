import logging
from pathlib import Path

from src.exceptions import ConfigError

ARQUIVO_LOG = Path(__file__).resolve().parents[1] / "logs" / "app.log"
FORMATO = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def configurar_logs(nivel: str) -> None:
    try:
        ARQUIVO_LOG.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(ARQUIVO_LOG, encoding="utf-8")
    except OSError as e:
        raise ConfigError(f"Não foi possível criar o arquivo de log em '{ARQUIVO_LOG}'.") from e
    handler.setFormatter(logging.Formatter(FORMATO))

    raiz = logging.getLogger()
    for h in list(raiz.handlers):  # remove handlers anteriores (ex.: de console)
        raiz.removeHandler(h)
        h.close()
    raiz.addHandler(handler)
    raiz.setLevel(nivel)
    
    # Filtra os logs de httpx para evitar duplicação
    logging.getLogger("httpx").setLevel(logging.WARNING)
