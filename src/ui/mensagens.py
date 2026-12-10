import questionary


def erro(texto: str) -> None:
    questionary.print(texto, style="fg:red")

def aviso(texto: str) -> None:
    questionary.print(texto, style="fg:yellow")

def sucesso(texto: str) -> None:
    questionary.print(texto, style="fg:green")

def info(texto: str) -> None:
    questionary.print(texto)