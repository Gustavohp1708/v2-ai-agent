# Documentação do projeto (lógica e código linha a linha)

Este documento descreve **como o programa funciona de ponta a ponta** e o papel de **cada linha** dos arquivos Python do repositório.

---

## Visão geral do fluxo

1. Você executa `main.py` (ou importa `ask_assistant` de outro módulo).
2. `ask_assistant` carrega **configurações** (`.env` + caminhos) via `get_settings()`.
3. `load_vectorstore()` garante que exista um índice FAISS em disco (`vectorstore/`). Se a pasta não existir, **indexa** os documentos em `docs/`.
4. O **retriever** busca trechos relevantes na base vetorial (MMR).
5. Os trechos viram **texto de contexto** com fonte e página.
6. O **prompt** junta instruções + contexto + pergunta.
7. O **ChatOpenAI** gera a resposta em texto; essa string é retornada e exibida.

```mermaid
flowchart LR
  A[main.py] --> B[ask_assistant]
  B --> C[get_settings]
  B --> D[load_vectorstore]
  D --> E{Pasta vectorstore existe?}
  E -- Não --> F[index_knowledge_base]
  F --> G[FAISS em disco]
  E -- Sim --> G
  D --> H[FAISS.load_local]
  B --> I[retriever.invoke]
  I --> J[_format_chunks]
  J --> K[PROMPT.format_messages]
  K --> L[ChatOpenAI.invoke]
  L --> M[Resposta texto]
```

---

## Pré-requisitos de execução

| Item | Função |
|------|--------|
| Arquivo `.env` na raiz do projeto | Variáveis de ambiente (ver `app/config.py`). |
| `OPENAI_MODEL` | Nome do modelo OpenAI usado pelo chat (obrigatório). |
| `OPENAI_TEMPERATURE` | Opcional; padrão `0.45` se omitido. |
| `EMBEDDINGS_MODEL` | Opcional; padrão `intfloat/multilingual-e5-small`. |
| Pasta `docs/` | PDFs e/ou `.md` que formam a base de conhecimento. |
| Pasta `vectorstore/` | Índice FAISS gerado automaticamente (ou após indexação). |

**Chave da API OpenAI:** o `ChatOpenAI` do LangChain usa a convenção padrão (`OPENAI_API_KEY` no ambiente, normalmente também no `.env` após `load_dotenv()`).

**Reindexar manualmente:** importe e chame `index_knowledge_base()` de `app.rag.indexer` (por exemplo em um REPL ou script curto). Isso recria `vectorstore/` a partir de `docs/`.

---

## Pacotes `app/*/__init__.py`

Estes arquivos só marcam diretórios como **pacotes Python** e podem carregar docstrings para documentação.

### `app/__init__.py`

| Linha | O que faz |
|-------|-----------|
| 1 | Docstring do pacote raiz `app`: identifica o pacote principal da aplicação. |

### `app/agent/__init__.py`

| Linha | O que faz |
|-------|-----------|
| 1 | Docstring do subpacote `agent`: orquestração e geração de respostas. |

### `app/rag/__init__.py`

| Linha | O que faz |
|-------|-----------|
| 1 | Docstring do subpacote `rag`: indexação, embeddings e recuperação de contexto. |

---

## `main.py` — ponto de entrada

| Linha | O que faz |
|-------|-----------|
| 1 | Importa `print` do pacote **Rich**: saída no terminal com formatação (cores/estilo) melhor que `print` built-in. |
| 3 | Importa `ask_assistant`, função principal que executa RAG + LLM. |
| 6 | Define `main()`: função que roda quando o script é executado como programa. |
| 7 | Define a string `pergunta` — é o texto enviado ao assistente (você pode alterar aqui ou ler de `input()`). |
| 8 | Chama `ask_assistant(pergunta)` e imprime o resultado com Rich. |
| 11–12 | Padrão Python: se o arquivo foi executado diretamente (`python main.py`), chama `main()`. Se for importado como módulo, não roda `main()` automaticamente. |

---

## `app/config.py` — configuração central

| Linha | O que faz |
|-------|-----------|
| 1 | Importa `os` para ler variáveis de ambiente. |
| 2 | Importa `dataclass` para declarar uma estrutura de dados simples e tipada. |
| 3 | Importa `Path` para caminhos de arquivo multiplataforma. |
| 5 | Importa `load_dotenv` do pacote `python-dotenv` para carregar `.env` para o ambiente do processo. |
| 8–9 | Decorador `@dataclass(frozen=True)`: gera `__init__`, `__repr__`, etc.; `frozen=True` impede alterar campos após criar o objeto (config imutável). |
| 9–15 | Classe `Settings`: contrato com todos os caminhos e parâmetros necessários à app. |
| 10 | `base_dir`: raiz do projeto (pasta que contém `app/`, `docs/`, etc.). |
| 11 | `docs_dir`: onde ficam os documentos fonte para indexação. |
| 12 | `vectorstore_dir`: onde o FAISS salva/carrega o índice. |
| 13 | `openai_model`: identificador do modelo de chat OpenAI. |
| 14 | `openai_temperature`: criatividade/aleatoriedade do modelo (float). |
| 15 | `embeddings_model`: nome do modelo Hugging Face usado para vetorizar texto. |
| 18 | Define `get_settings()` que devolve uma instância de `Settings`. |
| 19 | `load_dotenv()`: lê `.env` da pasta atual (e padrões) e define variáveis no processo. |
| 20 | `base_dir`: pasta pai de `app/` — sobe um nível a partir de `app/config.py` até a raiz do repo. |
| 21 | Lê `OPENAI_MODEL`, com default `""`, e remove espaços nas pontas com `strip()`. |
| 22–23 | Se o modelo estiver vazio, lança `ValueError` com mensagem clara (evita chamar a API sem modelo). |
| 25–31 | Retorna `Settings` preenchido: caminhos derivados de `base_dir`, modelo e temperatura do ambiente, embeddings com default se `EMBEDDINGS_MODEL` não existir. |

---

## `app/rag/embeddings.py` — modelo de embeddings

| Linha | O que faz |
|-------|-----------|
| 1 | Importa `HuggingFaceEmbeddings` (LangChain): encapsula modelo de sentence embeddings local via Hugging Face. |
| 3 | Importa `get_settings` para obter o nome do modelo e demais configs. |
| 6–7 | `build_embeddings()`: função factory que cria o objeto de embeddings. |
| 7 | Obtém `Settings` atual (carrega `.env` de novo via `get_settings` — idempotente). |
| 8–11 | Instancia `HuggingFaceEmbeddings` com `model_name` vindo de `settings.embeddings_model`. |
| 10 | `encode_kwargs={"normalize_embeddings": True}`: normaliza vetores (útil para similaridade de cosseno consistente). |

---

## `app/rag/indexer.py` — leitura de arquivos, chunking e gravação do FAISS

| Linha | O que faz |
|-------|-----------|
| 1 | Importa `Path` para manipular caminhos. |
| 3 | `PyPDFLoader`, `TextLoader`: carregadores LangChain para PDF e texto Markdown. |
| 4 | `FAISS`: vector store em memória/disco usado aqui para persistir o índice. |
| 5 | `RecursiveCharacterTextSplitter`: divide documentos longos em pedaços com sobreposição. |
| 7–8 | Imports de config e da factory de embeddings. |
| 11 | `_load_file(path)`: função interna (prefixo `_`) que recebe um `Path` e devolve lista de documentos LangChain. |
| 12 | Pega a extensão do arquivo em minúsculas (`.PDF` vira `.pdf`). |
| 13–14 | Se for PDF: carrega páginas com `PyPDFLoader`, `.load()` materializa lista de `Document`. |
| 15–16 | Se for Markdown (tratado como `.md`): `TextLoader` com UTF-8. |
| 17–18 | Outros tipos: retorna lista vazia (ignora arquivo). |
| 20–22 | Para cada documento carregado, preenche metadados `filename` (nome do arquivo) e `source` (caminho completo) — usados depois nas citações. |
| 23 | Devolve a lista de documentos (possivelmente várias páginas por PDF). |
| 26 | `index_knowledge_base()`: função pública que reconstrói o índice a partir de `docs/`. |
| 27 | Carrega settings (paths, etc.). |
| 28 | `docs`: acumula todos os documentos lidos. |
| 29 | `seen`: conjunto de caminhos já processados (evita duplicar o mesmo arquivo). |
| 31 | Itera padrões `*.pdf` e `*.md`. |
| 32 | `rglob(pattern)` busca recursivamente em `docs_dir`. |
| 33 | `resolve()` normaliza o caminho absoluto. |
| 34–35 | Se já vimos esse caminho, pula (segurança contra duplicata). |
| 36 | Marca como visto. |
| 37 | Estende `docs` com o retorno de `_load_file` (pode ser vazio se tipo ignorado). |
| 39–43 | Se após varrer não há documentos, levanta `FileNotFoundError` com mensagem orientando a colocar arquivos em `docs/`. |
| 45 | Cria o splitter: pedaços de até 800 caracteres com 120 de sobreposição entre pedaços adjacentes (mantém contexto na fronteira). |
| 46 | `split_documents` quebra cada documento em múltiplos chunks mantendo metadata quando possível. |
| 48 | `FAISS.from_documents`: calcula embeddings de cada chunk e monta o índice em memória. |
| 49 | `save_local`: grava arquivos do índice em `vectorstore_dir` (ex.: `index.faiss`, `index.pkl`). |
| 50 | Imprime quantos chunks foram indexados e o destino (feedback ao operador). |

---

## `app/rag/vectorstore.py` — carregar índice ou indexar se faltar

| Linha | O que faz |
|-------|-----------|
| 1 | Importa tipo/classe `FAISS` para anotação de retorno e uso estático `load_local`. |
| 3–5 | Imports: settings, embeddings, e `index_knowledge_base` para criar índice sob demanda. |
| 8 | `load_vectorstore()` devolve instância `FAISS` pronta para busca. |
| 9 | Lê configuração atual. |
| 10–11 | Se a pasta `vectorstore` **não** existir, chama `index_knowledge_base()` (cria pasta e arquivos). |
| 13–17 | `FAISS.load_local`: lê índice do disco. |
| 14 | Caminho string da pasta do vector store. |
| 15 | Passa a **mesma** função de embeddings usada na indexação (obrigatório para dimensão e modelo alinhados). |
| 16 | `allow_dangerous_deserialization=True`: necessário porque o índice pickle pode executar código ao desserializar — só use índices que **você** gerou (confiança local). |

---

## `app/agent/service.py` — RAG + prompt + LLM

| Linha | O que faz |
|-------|-----------|
| 1 | `ChatPromptTemplate`: template de mensagens com placeholders `{context}` e `{question}`. |
| 2 | `ChatOpenAI`: cliente de chat OpenAI no LangChain. |
| 4–5 | Imports de config e carregamento do vector store. |
| 8–25 | `PROMPT`: string longa com instruções de persona, regras anti-alucinação, estrutura da resposta e placeholders — define o comportamento do assistente. |
| 28 | `_format_chunks(chunks)`: converte lista de documentos recuperados em um único bloco de texto para o prompt. |
| 29 | Lista acumuladora de strings formatadas. |
| 30 | Para cada chunk recuperado pelo retriever. |
| 31 | Lê metadado `filename` ou usa fallback. |
| 32 | Lê metadado `page` ou fallback (PDFs costumam ter número de página). |
| 33 | Monta linha com rótulo de fonte + conteúdo do chunk. |
| 34 | Junta todos os blocos com linha dupla entre eles (legibilidade no prompt). |
| 37 | `ask_assistant(question)`: API principal — recebe pergunta, devolve string resposta. |
| 38 | Carrega settings. |
| 39 | Obtém FAISS (indexa antes se necessário). |
| 40–43 | `as_retriever`: configura busca no vector store. |
| 41 | `search_type="mmr"`: *Maximal Marginal Relevance* — equilibra relevância com diversidade (reduz trechos quase repetidos). |
| 42 | `k=4`: retorna 4 documentos/chunks finais; `fetch_k=20`: considera 20 candidatos antes do rerank MMR. |
| 44–47 | Instancia o LLM com modelo e temperatura vindos de `Settings`. |
| 49 | `retriever.invoke`: dado o texto de consulta, retorna os chunks mais relevantes; o prefixo `query:` é apenas convenção de texto (o embedding usa a string inteira). |
| 50 | Formata chunks em texto único com fontes. |
| 51 | `format_messages`: substitui `{context}` e `{question}` no template, produzindo mensagens no formato esperado pelo chat model. |
| 52 | `llm.invoke`: envia ao OpenAI e recebe objeto de resposta. |
| 53 | Retorna só o conteúdo textual da mensagem assistente (`str`). |

---

## Arquivos em `vectorstore/` (`index.faiss`, `index.pkl`, etc.)

Não são código Python: são **dados** do índice FAISS (vetores + metadados serializados). São gerados por `index_knowledge_base()` e lidos por `load_vectorstore()`. Não edite manualmente.

---

## Resumo mental

- **`config`**: onde está tudo que muda por ambiente (modelo, paths, temperatura).
- **`rag`**: transforma `docs/` em vetores e recupera trechos parecidos com a pergunta.
- **`agent`**: junta trechos + pergunta no prompt e chama o modelo de linguagem.
- **`main`**: exemplo mínimo de uso.

Se você alterar documentos em `docs/`, apague ou atualize `vectorstore/` e rode a indexação de novo para o assistente refletir o conteúdo novo.
