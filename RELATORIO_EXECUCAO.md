# Relatório de Execução — P0: Planejador de Rotina com LLM

**Problema:** montar, pelo terminal, um plano de rotina para o dia a partir das tarefas pendentes e das preferências pessoais do usuário.
**LLM:** Google Gemini, via API REST `generateContent`.
**Vídeo:** [https://youtu.be/CY11DUuE5_A](https://youtu.be/CY11DUuE5_A)
**Repositório:** tags `p0-basico`, `p0-intermediario` e `p0-avancado`; PRs #1 e #2.

## Evolução por nível

**Básico (`p0-basico`).** Primeiro fluxo funcional: menu no terminal (`questionary`) com as seções Perfil, Tarefas e Plano do dia. O texto digitado é enviado ao Gemini por uma requisição HTTP feita com `httpx`, e a resposta é mostrada e salva em arquivos de texto locais. Chave e URL ficam no `.env`. Ao final da etapa, entradas vazias e a geração de plano sem perfil ou tarefas já eram bloqueadas.

**Intermediário (`p0-intermediario`, PR #1).** Reorganização em camadas (`ui`, `services`, `llm`, `repositories`, `exceptions`, `config`), com uma classe base comum para as três seções. Criação de exceções próprias com mensagens compreensíveis para configuração ausente ou inválida, credencial ausente ou inválida, limite de uso, indisponibilidade, falha de rede, timeout e resposta vazia ou malformada; o menu captura esses erros e volta ao início em vez de encerrar. Inclusão do `.env.example`, de um script de demonstração dos erros simulados e da documentação dos testes reais e simulados.

**Avançado (`p0-avancado`, PR #2).** Parâmetros do modelo (`temperature`, `maxOutputTokens`, `topP`), timeout e nível de log movidos para `config.yaml`, com validação. O cliente do LLM virou uma classe criada uma vez e injetada nos services. Inclusão de logs em arquivo só com metadados, de teste automatizado com `pytest` sem chamada real, da documentação de versões e da validação em ambiente limpo.

## Decisões principais

| Decisão tomada | Alternativa considerada | Justificativa |
|---|---|---|
| Chamar a API REST do Gemini diretamente com `httpx` | Usar um SDK (`google-genai` ou a biblioteca da OpenAI no endpoint compatível) | Montar a requisição e ler os códigos de status à mão deixa explícita a integração REST e permite mapear cada falha (400, 429, 5xx, timeout) para uma mensagem própria. |
| Arquitetura em camadas, com o cliente do LLM injetado nos services | Manter tudo no `main.py`, como no Básico | Separa as responsabilidades pedidas no Intermediário e permite testar a lógica trocando só a chamada HTTP, sem simular o menu. |
| `config.yaml` validado de forma estrita, com erro claro ao encontrar algo inválido | Voltar silenciosamente para os valores padrão quando o arquivo tivesse erro | Uma primeira versão fazia o fallback silencioso: um YAML quebrado era ignorado sem aviso. Falhar com mensagem clara evita rodar com uma configuração diferente da que o usuário acredita estar usando. |
| Logs em arquivo, só com metadados | Logar no terminal ou registrar o conteúdo enviado ao modelo | O conteúdo é pessoal (rotina, hábitos, tarefas). Tamanho, latência, status e tipo de erro bastam para entender a execução sem guardar dados sensíveis, e o arquivo não polui o menu. |
| Guardar perfil, tarefas e plano como texto livre em `.txt` | Saída estruturada em JSON, validada com Pydantic | Mantém o P0 pequeno e os dados legíveis. A desvantagem (a saída não é verificável por regras) está registrada nas limitações. |

## Testes e resultados

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| Fluxo completo (real) | `.env` válido; Perfil, Tarefas e Plano → Criar | Plano do dia gerado, exibido e salvo | ✅ Plano gerado e salvo |
| Entrada vazia (real) | Enter sem digitar nada | Bloqueio antes de chamar o LLM | ✅ "A entrada não pode ser vazia." |
| Plano sem dados (real) | Plano → Criar sem perfil ou tarefas | Bloqueio com orientação | ✅ "Por favor, preencha seu perfil e suas tarefas…" |
| Credencial ausente (real) | `GEMINI_API_KEY=` vazio | Mensagem clara, sem traceback | ✅ "Erro de configuração: GEMINI_API_KEY não definida…" |
| Credencial inválida (real) | `GEMINI_API_KEY=chave-invalida-123`, chamada à API | Erro amigável, chave fora da mensagem e do log | ✅ API respondeu HTTP 400; "Chave de API inválida…"; log só com o tipo do erro |
| Configuração ausente (real) | `.env` renomeado | Mensagem clara | ✅ "GEMINI_URL não definida…" |
| `config.yaml` inválido (real) | `temperatura` no lugar de `temperature` | Mensagem clara, sem iniciar o menu | ✅ "Parâmetros não permitidos em 'geracao': temperatura" |
| Falha de comunicação (real) | Wi-Fi desligado → Perfil → Criar | Mensagem compreensível e volta ao menu | ✅ "Não foi possível conectar ao serviço. Verifique sua internet." |
| Credencial inválida (automatizado) | `pytest`: resposta simulada HTTP 400 "API key not valid" | `CredencialInvalidaError` sem a chave na mensagem | ✅ passou |
| Falha de comunicação (automatizado) | `pytest`: `httpx.ConnectError` simulado | `FalhaComunicacaoError` | ✅ passou |
| Timeout (automatizado) | `pytest`: `httpx.ReadTimeout` simulado | `TimeoutLlmError` | ✅ passou (`3 passed` no total) |
| Erros de rede e da API (simulados) | Timeout, 429, 503, 502 em HTML, sem conexão, resposta vazia, sem `candidates`, não-JSON | Exceção específica e mensagem amigável para cada caso | ✅ Todos os 13 cenários corretos no script de simulação do Intermediário (tag `p0-intermediario`); rede e timeout seguem cobertos pelo pytest |
| Ambiente limpo | Cópia nova, venv novo, Python 3.12, só o README | Instala, testes passam, erros tratados | ✅ Com 3 problemas encontrados e corrigidos (abaixo) |
| Versão do Python | Mesmo código com Python 3.11 | Falha documentada | ✅ `ImportError` em `typing.override`; requisito de 3.12+ documentado |

## Falhas e limitações

**1. Script de simulação quebrado depois da refatoração.**
- *O que aconteceu:* no Avançado, o cliente do LLM deixou de ser uma função de módulo (`chamar_llm`) e virou a classe `LlmClient`. O script `scripts/simular_erros.py`, do Intermediário, continuou chamando a função antiga e passou a falhar com `AttributeError`.
- *Como foi identificado:* na validação em ambiente limpo, ao executar o script seguindo a documentação.
- *Como foi tratado:* o script foi removido, porque o teste com `pytest` passou a cumprir esse papel de forma automática. A lição foi que uma demonstração manual não avisa quando quebra; um teste automatizado avisa.

**2. Erro na configuração ignorado sem aviso.**
- *O que aconteceu:* a primeira versão do carregamento do `config.yaml` capturava os erros de leitura e sintaxe e devolvia valores padrão sem avisar; com isso, um arquivo quebrado era simplesmente ignorado.
- *Como foi identificado:* em revisão de código, antes do commit.
- *Como foi tratado:* o carregamento passou a lançar `ConfigError` com mensagem específica, exibida antes de abrir o menu.

**3. Limitações que permanecem.**
- *Saída não determinística:* o plano é texto livre gerado pelo modelo, então não há como verificar automaticamente se ele respeita todas as preferências. Permanece porque estruturar a saída (JSON validado) ampliaria o escopo do P0; está nos próximos passos.
- *Cobertura de testes:* três cenários são automatizados (credencial inválida, falha de conexão e timeout). Limite de uso, serviço indisponível, resposta malformada e `config.yaml` inválido foram verificados por testes reais, pela simulação do Intermediário e na validação em ambiente limpo, mas não estão automatizados.
- *Python 3.12+:* o uso de `typing.override` impede rodar em versões anteriores. Foi mantido e documentado.

## Uso de IA no desenvolvimento

**Ferramenta:** Claude (Anthropic), usado em conversa ao longo de todo o projeto, com acesso à pasta do repositório para revisar o código.

| Tarefa delegada | Resultado aproveitado | Correções ou alterações minhas | Forma de verificação |
|---|---|---|---|
| Definir o escopo do P0 a partir da ideia do "Jarvis" | Recorte em "plano do dia por texto"; integrações e agendamento ficaram para depois | Escolhi o fluxo com menu e as três seções | Comparação com os limites do enunciado |
| Sugerir organização do código | Arquitetura em camadas e separação das responsabilidades | Implementei com classes e uma classe base para as seções, além do que foi sugerido | Execução da aplicação a cada etapa |
| Revisar o código antes de cada tag | Apontou bugs reais: estilo `fg-yellow` inválido que quebrava o Ctrl+C, 502 em HTML tratado como "resposta ilegível", fallback silencioso do YAML, erros de sintaxe e de import no `config.py` | Corrigi cada ponto no meu código | Reexecução da aplicação e testes simulados após cada correção |
| Escrever o script de simulação de erros (Intermediário) | Script com 13 cenários sem chamar a API | Removido no Avançado, substituído pelo pytest | Execução do script e do pytest |
| Desenhar os logs e o modelo de teste | Formato dos logs (só metadados) e teste de credencial inválida | Comecei com um teste (credencial inválida) e depois acrescentei os de falha de conexão e timeout, para cobrir as evidências exigidas | `pytest -v` e inspeção do `logs/app.log` com chave falsa |
| Redigir README, descrições de PR e este relatório; executar a validação em ambiente limpo | Documentação e registro da validação | Revisei o conteúdo e completei o que depende de mim (vídeo, reflexão, teste com a minha chave) | Leitura e execução dos passos do README |

## Reflexão final

**Principal aprendizado:** a parte difícil não foi fazer o modelo responder, e sim tudo em volta dele: prever o que pode dar errado (chave, rede, resposta estranha), dar uma mensagem útil para cada caso e garantir que outra pessoa consiga rodar o projeto do zero.

**Competência mais desenvolvida:** C03 (integração com serviços externos por APIs REST), ao mapear cada resposta e falha da API do Gemini para um tratamento próprio, sem expor a chave.

**Aspecto que ainda precisa ser aprimorado:** cobertura de testes automatizados. Hoje três cenários são automatizados; o próximo passo é transformar os demais cenários de erro e a validação do `config.yaml` em testes, para que mudanças futuras não quebrem nada sem aviso.
