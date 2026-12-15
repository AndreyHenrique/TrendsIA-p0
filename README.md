# TrendsIA — Planejador de Rotina com LLM

> **Problema:** montar, pelo terminal, um plano de rotina para o dia a partir das minhas tarefas pendentes e das minhas preferências pessoais.

Projeto P0 do curso ("Primeiro fluxo com LLM"). A aplicação usa a API do **Google Gemini** para interpretar texto livre e gerar um plano do dia que concilia o que a pessoa *precisa* fazer com os hábitos de que ela *não abre mão*.

É também o primeiro módulo de um assistente pessoal maior (um "Jarvis"), que será evoluído nos próximos projetos.

🎥 **Vídeo de demonstração (4:42):** [https://youtu.be/CY11DUuE5_A](https://youtu.be/CY11DUuE5_A)

📄 **Relatório de execução:** [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md)

## Para quem é

Para mim, em primeiro lugar: concilio estudos, trabalho e projetos pessoais, e todo dia preciso decidir em que ordem fazer as coisas sem abrir mão dos hábitos que me mantêm bem. Serve também para qualquer pessoa com muitas frentes paralelas (estudantes que trabalham, profissionais com projetos pessoais) que prefere descrever o dia em texto livre a preencher uma agenda campo por campo.

## Por que um LLM?

As tarefas e preferências chegam em linguagem natural ("academia de manhã", "revisar o artigo até sexta", "ler antes de dormir"). Encaixar isso numa rotina exige interpretar texto ambíguo e equilibrar preferências subjetivas, algo que regras fixas fazem mal e um modelo de linguagem faz bem.

## Como funciona

1. A pessoa descreve seus hábitos e preferências (**Perfil**) e suas pendências (**Tarefas**) em texto livre.
2. Para cada descrição, a aplicação monta uma solicitação com instruções (prompt) e envia à API REST do Gemini, que devolve um resumo organizado. O resultado é salvo localmente em `data/`.
3. Em **Plano do dia**, a aplicação junta perfil e tarefas numa única solicitação e o Gemini devolve uma rotina do dia, que também pode ser ajustada com novos pedidos em texto livre.
4. Erros de configuração, de rede ou da API são convertidos em mensagens compreensíveis, e o programa volta ao menu.

## Funcionalidades

Menu interativo no terminal com três seções:

| Seção | O que faz |
|---|---|
| **Perfil** | Mostra seus hábitos e preferências. Para criar ou editar, você descreve em texto livre e o LLM gera um resumo organizado. |
| **Tarefas** | Mostra suas tarefas pendentes. Para criar ou editar, você descreve em texto livre e o LLM organiza a lista. |
| **Plano do dia** | Gera uma rotina do dia combinando perfil + tarefas. Também permite pedir ajustes no plano. |

Os dados ficam em arquivos de texto locais na pasta `data/` (ignorada pelo Git, por conter informações pessoais).

## Requisitos

- **Python 3.12 ou superior.** O código usa `typing.override`, que não existe no 3.11: com uma versão anterior, o programa falha ao iniciar com `ImportError: cannot import name 'override'`.
- Uma chave da API do Gemini (gratuita no [Google AI Studio](https://aistudio.google.com/)).

Versões usadas e validadas:

| Componente | Versão | Uso |
|---|---|---|
| Python | 3.12 | linguagem |
| `httpx` | 0.29.0 | requisições REST à API do Gemini |
| `python-dotenv` | 1.2.4 | carregar a chave e a URL do `.env` |
| `questionary` | 2.1.1 | menus e entradas interativas no terminal |
| `PyYAML` | 6.0.4 | ler os parâmetros do `config.yaml` |
| `pytest` | 9.2.0 | testes automatizados |

O `requirements.txt` declara versões mínimas (`>=`); a tabela mostra as versões efetivamente instaladas na validação em ambiente limpo.

## Instalação

```bash
git clone https://github.com/AndreyHenrique/TrendsIA-p0.git
cd TrendsIA-p0

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

python --version          # confira: precisa ser 3.12 ou superior
pip install -r requirements.txt
```

## Configuração do acesso ao LLM

**Provedor escolhido:** Google Gemini API, acessada pela interface REST `generateContent` (não o LLM institucional). Eventuais custos são de responsabilidade do usuário; a cota gratuita é suficiente para este projeto.

1. Gere uma chave em [Google AI Studio](https://aistudio.google.com/) → **Get API key**.
2. Copie o arquivo de exemplo e preencha a chave:

```bash
# Linux/macOS
cp .env.example .env
# Windows (PowerShell)
Copy-Item .env.example .env
```

```env
GEMINI_API_KEY=sua-chave-aqui
GEMINI_URL=https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent
```

| Variável | Para que serve |
|---|---|
| `GEMINI_API_KEY` | Sua chave. É enviada no cabeçalho `X-goog-api-key` e nunca aparece no código, nos logs ou nas mensagens de erro. |
| `GEMINI_URL` | Endpoint REST do modelo. Para usar outro modelo, troque o nome na URL (confira os disponíveis no AI Studio). |

> ⚠️ O `.env` está no `.gitignore`. **Nunca** faça commit da sua chave. O `.env.example` contém apenas a URL e a chave em branco.

## Parâmetros do modelo (`config.yaml`)

Os parâmetros de geração e da requisição ficam em `config.yaml`, na raiz do projeto, e podem ser alterados **sem modificar o código**. Reinicie o programa depois de alterar.

```yaml
geracao:                 # enviado ao Gemini como generationConfig
  temperature: 0.4       # 0 = respostas mais previsíveis; valores maiores = mais variadas
  maxOutputTokens: 2048  # tamanho máximo da resposta
  topP: 0.95             # diversidade do vocabulário

requisicao:
  timeout: 60            # segundos até desistir de esperar o modelo

logs:
  nivel: INFO            # DEBUG, INFO, WARNING, ERROR ou CRITICAL
```

| Situação | Comportamento |
|---|---|
| `config.yaml` não existe | usa os valores padrão acima |
| Seção `logs` ausente | usa `INFO` |
| Erro de sintaxe no YAML | `Erro de configuração: O config.yaml tem um erro de sintaxe.` |
| Chave desconhecida (ex.: `temperatura`) | `Erro de configuração: Parâmetros não permitidos em 'geracao': temperatura` |
| Valor não numérico (ex.: `temperature: alto`) | `Erro de configuração: 'geracao.temperature' deve ser um número.` |
| Nível de log inválido | `Erro de configuração: 'logs.nivel' deve ser um destes: ...` |

Nos casos de erro, o programa mostra a mensagem e encerra sem traceback, antes de abrir o menu.

## Execução

```bash
python main.py
```

Navegue com as setas e confirme com Enter. Ordem sugerida no primeiro uso: **Perfil → Criar**, **Tarefas → Criar**, **Plano do dia → Criar**. Para sair, escolha **Sair...** ou pressione Ctrl+C.

## Exemplo de uso

**Perfil (entrada):**
```
Acordo às 6h, vou para a academia todo dia de manhã e gosto de ler antes de dormir.
```

**Tarefas (entrada):**
```
Revisar o artigo, estudar para a prova de banco de dados e fazer a lista de compras.
```

**Plano do dia (saída, resumida):**
```
06:00 – Acordar e café da manhã
06:30 – Academia
08:30 – Estudar para a prova de banco de dados (foco total pela manhã)
...
22:30 – Leitura antes de dormir
Salvo com sucesso.
```

*(A saída real varia a cada execução, pois é gerada pelo modelo.)*

**Entrada inválida:**
```
? Descreva suas tarefas pendentes:
A entrada não pode ser vazia.
```

## Arquitetura

O código segue uma arquitetura em camadas, para que cada responsabilidade fique em um lugar só:

```
TrendsIA-p0/
├── main.py                          # ponto de entrada: carrega config, logs e abre o menu
├── config.yaml                      # parâmetros do modelo, da requisição e dos logs
├── src/
│   ├── config.py                    # carregamento e validação da configuração (.env + config.yaml)
│   ├── logs.py                      # configuração dos logs em arquivo
│   ├── ui/
│   │   ├── menu.py                  # captura da entrada e apresentação do resultado
│   │   └── mensagens.py             # mensagens coloridas de erro, aviso e sucesso
│   ├── services/                    # regras de negócio e preparação da solicitação (prompts)
│   │   ├── base_service.py
│   │   ├── perfil_service.py
│   │   ├── tarefas_service.py
│   │   └── plano_service.py         # exige perfil e tarefas antes de gerar o plano
│   ├── llm/llm_client.py            # chamada ao modelo e tratamento da resposta
│   ├── repositories/arquivo_repository.py   # leitura e gravação em data/
│   └── exceptions/                  # erros previstos, com mensagens para o usuário
├── tests/                           # testes automatizados (pytest)
├── pytest.ini
├── .env.example
├── requirements.txt
├── data/                            # criada automaticamente (não versionada)
└── logs/                            # criada automaticamente (não versionada)
```

| Responsabilidade | Onde fica |
|---|---|
| Captura da entrada | `src/ui/menu.py` (`pedir_texto`, `sub_menu`) |
| Carregamento da configuração | `src/config.py` |
| Preparação da solicitação | `src/services/*` (prompts de cada seção) |
| Chamada ao modelo | `src/llm/llm_client.py` (`enviar`) |
| Tratamento da resposta | `src/llm/llm_client.py` (`verificar_status`, `prepara_resposta_usuario`) |
| Apresentação do resultado | `src/ui/menu.py` (`menu_secao`) e `src/ui/mensagens.py` |

O `LlmClient` é criado uma vez no `main.py`, com a configuração já carregada, e injetado nos services. Os erros previstos herdam de `AppError` e são capturados no menu: a mensagem é exibida e o programa **volta ao menu** em vez de encerrar com um traceback.

## Tratamento de erros

| Situação | Exceção | Mensagem exibida |
|---|---|---|
| Entrada vazia | (validação na UI) | A entrada não pode ser vazia. |
| `GEMINI_URL` ausente | `UrlAusenteError` | GEMINI_URL não definida. Configure-a no arquivo .env. |
| `GEMINI_URL` inválida | `UrlInvalidaError` | GEMINI_URL inválida. Verifique-a no arquivo .env. |
| Modelo inexistente (HTTP 404) | `UrlInvalidaError` | Modelo não encontrado. Confira o nome do modelo na GEMINI_URL. |
| `GEMINI_API_KEY` ausente | `CredencialAusenteError` | GEMINI_API_KEY não definida. Configure-a no arquivo .env. |
| Chave inválida (HTTP 400/401/403) | `CredencialInvalidaError` | Chave de API inválida. Verifique a GEMINI_API_KEY no .env. |
| Limite de uso (HTTP 429) | `ServicoIndisponivelError` | Limite de uso da API atingido. Aguarde um pouco e tente novamente. |
| Serviço fora do ar (HTTP 5xx) | `ServicoIndisponivelError` | O serviço está indisponível no momento (503). Tente novamente. |
| Sem internet / DNS | `FalhaComunicacaoError` | Não foi possível conectar ao serviço. Verifique sua internet. |
| Timeout | `TimeoutLlmError` | O modelo demorou demais para responder. Tente novamente. |
| Resposta vazia | `RespostaInesperadaError` | O modelo retornou uma resposta vazia. |
| Resposta fora do formato | `RespostaInesperadaError` | O modelo retornou uma resposta em formato inesperado. |
| Resposta que não é JSON | `RespostaInesperadaError` | O serviço retornou uma resposta ilegível. |
| `config.yaml` inválido | `ConfigError` | (ver tabela da seção de parâmetros) |
| Plano sem perfil/tarefas | `DadosIncompletosError` | Por favor, preencha seu perfil e suas tarefas antes de tentar criar um plano. |
| Erro ao ler/gravar `data/` | `RepositorioError` | Não foi possível ler/salvar os dados (...). |
| Ctrl+C durante uma operação | — | Operação cancelada |

Nenhuma mensagem mostra a chave ou o corpo bruto da resposta da API.

## Logs

A execução é registrada em `logs/app.log` (a pasta é criada automaticamente e está no `.gitignore`). O nível é definido em `config.yaml` → `logs.nivel`. Os logs vão só para o arquivo, para não poluir o menu.

Exemplo real, gerado na validação em ambiente limpo com uma chave inválida:

```
2026-12-10 19:05:27,591 | INFO     | src.llm.llm_client | Chamada ao LLM iniciada | entrada=5 caracteres
2026-12-10 19:05:27,896 | ERROR    | src.llm.llm_client | Chamada ao LLM falhou | erro=CredencialInvalidaError | latencia=0.31s
```

**O que é registrado:** início e fim de cada chamada ao LLM, tamanho da entrada e da resposta (em caracteres), status HTTP, latência, tipo do erro e eventos dos services (perfil gerado, plano atualizado, plano bloqueado por falta de dados).

**O que nunca é registrado:** a chave da API, o conteúdo do perfil, das tarefas e do plano, o prompt enviado e o texto da resposta do modelo. Os logs internos da biblioteca `httpx` ficam no nível `WARNING`, para não duplicar as requisições.

## Testes

### Testes automatizados (sem chamar a API)

```bash
pytest -v
```

Os testes de `tests/test_llm_client.py` montam uma configuração falsa e substituem a chamada HTTP por uma resposta ou falha simulada. Eles verificam que:

| Teste | Situação simulada | Resultado verificado |
|---|---|---|
| `test_credencial_invalida_gera_erro_amigavel_sem_expor_chave` | Gemini responde **HTTP 400 "API key not valid"** | `CredencialInvalidaError`, com a chave **fora** da mensagem de erro |
| `test_falha_de_rede_gera_erro_amigavel[sem_conexao]` | A conexão falha (`httpx.ConnectError`) | `FalhaComunicacaoError` ("Não foi possível conectar ao serviço…") |
| `test_falha_de_rede_gera_erro_amigavel[timeout]` | O modelo não responde a tempo (`httpx.ReadTimeout`) | `TimeoutLlmError` ("O modelo demorou demais…") |

Nenhuma requisição real é feita e nenhuma chave é necessária para rodá-los.

Saída:

```
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0
tests/test_llm_client.py::test_credencial_invalida_gera_erro_amigavel_sem_expor_chave PASSED [ 33%]
tests/test_llm_client.py::test_falha_de_rede_gera_erro_amigavel[sem_conexao] PASSED [ 66%]
tests/test_llm_client.py::test_falha_de_rede_gera_erro_amigavel[timeout] PASSED [100%]
============================== 3 passed in 0.08s ===============================
```

### Testes reais (API do Gemini de verdade)

| Cenário | Como reproduzir | Resultado |
|---|---|---|
| Fluxo normal | `.env` correto → Perfil, Tarefas e Plano → Criar | Plano gerado e salvo |
| Credencial ausente | Deixe `GEMINI_API_KEY=` vazio no `.env` | `Erro de configuração: GEMINI_API_KEY não definida. Configure-a no arquivo .env.` |
| Credencial inválida | Use `GEMINI_API_KEY=chave-invalida-123` | `Chave de API inválida. Verifique a GEMINI_API_KEY no .env.` (a API respondeu HTTP 400 "API key not valid") |
| Configuração ausente | Renomeie o `.env` | `Erro de configuração: GEMINI_URL não definida. Configure-a no arquivo .env.` |
| `config.yaml` com chave errada | Troque `temperature` por `temperatura` | `Erro de configuração: Parâmetros não permitidos em 'geracao': temperatura` |
| Entrada vazia | Pressione Enter sem digitar nada | `A entrada não pode ser vazia.` (nenhuma chamada é feita) |
| Falha de comunicação | Desligue o Wi-Fi e tente criar um perfil | `Não foi possível conectar ao serviço. Verifique sua internet.` (o programa volta ao menu) |

## Validação em ambiente limpo

**Data:** 10/12/2026. **Ambiente:** cópia nova do repositório (commit `47807d1`) em uma pasta vazia, ambiente virtual novo criado com Python 3.12.3, seguindo apenas este README.

| Etapa | Resultado |
|---|---|
| `python -m venv .venv` + `pip install -r requirements.txt` | ✅ instalou `httpx` 0.29.0, `python-dotenv` 1.2.4, `questionary` 2.1.1, `PyYAML` 6.0.4, `pytest` 9.2.0 |
| `pytest -v` | ✅ `1 passed`, sem `.env` e sem acesso à API |
| `cp .env.example .env` sem preencher a chave → `python main.py` | ✅ `Erro de configuração: GEMINI_API_KEY não definida...`, encerrou sem traceback |
| Chave inválida, chamada real ao Gemini | ✅ `Chave de API inválida...`; o log registrou só o tipo do erro e a latência, sem a chave |
| `config.yaml` com `temperatura` no lugar de `temperature` | ✅ `Erro de configuração: Parâmetros não permitidos em 'geracao': temperatura` |
| Mesmo código com Python 3.11 | ❌ `ImportError: cannot import name 'override' from 'typing'` (esperado) |

**Problemas encontrados e correções:**

1. **`scripts/simular_erros.py` quebrado.** O script de demonstração do nível intermediário ainda chamava a função `chamar_llm` do módulo, que deixou de existir quando o cliente virou a classe `LlmClient` (`AttributeError: module 'src.llm.llm_client' has no attribute 'chamar_llm'`). **Correção:** o script foi removido, porque o teste automatizado com pytest o substitui.
2. **`.pytest_cache/` não era ignorado.** Rodar `pytest` cria essa pasta, que seria incluída num `git add .`. **Correção:** adicionada ao `.gitignore`.
3. **Python 3.11 não funciona.** O requisito de Python 3.12+ já estava documentado, mas o motivo e o erro exibido foram explicitados na seção de requisitos, com a instrução de conferir `python --version` antes de instalar.

O fluxo normal com uma chave válida (criar perfil, tarefas e plano pelo menu) foi validado pelo autor no próprio computador, com a sua chave.

## Escopo e limites do projeto

Este é um projeto pequeno, de propósito. Fazem parte dele: aplicação em Python executada localmente no terminal, uma única integração com um LLM (Gemini), entrada e saída em texto, tratamento de erros, logs, testes e documentação.

Ficam **fora** do escopo: interface gráfica ou web, banco de dados (os dados ficam em arquivos de texto), autenticação de usuários, integração com outras ferramentas (Notion, Google Calendar), agentes que agem sozinhos, comparação entre modelos e implantação em nuvem. O LLM apenas interpreta e gera texto; quem decide o que salvar e quando chamar o modelo é o código.

## Limitações conhecidas

- O plano é gerado para um dia por vez; não há planejamento semanal.
- Os dados ficam em arquivos de texto locais, sem histórico de versões.
- Os testes automatizados cobrem credencial inválida, falha de conexão e timeout. Os demais erros (limite de uso, serviço indisponível, resposta malformada, `config.yaml` inválido) foram verificados por testes reais, pela simulação do nível intermediário e na validação em ambiente limpo, mas não estão automatizados.

## Vídeo de demonstração

[https://youtu.be/CY11DUuE5_A](https://youtu.be/CY11DUuE5_A) (não listado, com legendas revisadas)

Em menos de 5 minutos, o vídeo mostra: o problema e o público, a organização do repositório, a execução normal (criação de tarefas, perfil e plano do dia), a validação de entrada vazia, o tratamento de credencial inválida com chamada real à API e o log sem a chave, a decisão de chamar a API REST diretamente com `httpx`, o teste automatizado com pytest e a reflexão sobre limitações e uso de IA.

## Próximos passos (fora do escopo do P0)

- Integração com Notion e Google Calendar como fontes de tarefas;
- Execução agendada (plano enviado automaticamente toda noite);
- Planejamento semanal.

## Uso de IA no desenvolvimento

O detalhamento (ferramenta, tarefas, o que foi aproveitado, o que foi corrigido e como foi verificado) está no [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md#uso-de-ia-no-desenvolvimento). Em resumo: usei o Claude ao longo do projeto para discutir o escopo, sugerir a arquitetura em camadas e revisar o código a cada etapa. Também com ele, desenvolvi o script de simulação de erros do nível intermediário, a configuração de logs, o modelo do teste automatizado, este README e a validação em ambiente limpo. A implementação principal da aplicação (menu, services, cliente do LLM, configuração e tratamento de erros) foi feita por mim.
