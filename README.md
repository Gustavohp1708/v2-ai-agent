# Nexi

A **Nexi** é uma plataforma de Inteligência Artificial criada para auxiliar empresas de forma rápida, inteligente, centralizada e totalmente personalizável.

Seu principal objetivo é facilitar o acesso a informações internas da empresa, respondendo dúvidas sobre processos, políticas, operações e qualquer outro tema relevante para o dia a dia corporativo.

---

### Front-end construído com Angular 17 (https://github.com/Gustavohp1708/nexi-front-end)
### Back-end: Java 17 + Spring Boot (https://github.com/Gustavohp1708/nexi-back-end)

---

### Camada de IA: Pyhton + LangChain 

## Solução
- Carrega documentos em `docs/` (Markdown/PDF)
- Indexa o conteúdo usando FAISS e embeddings
- Usa OpenAI via LangChain para gerar respostas contextualizadas
- Expõe API REST com FastAPI para chat

## Arquitetura
- `app/server.py`: API FastAPI com endpoint `/chat`
- `app/agent/service.py`: lógica do assistente e prompt
- `app/config.py`: configurações via `.env`
- `app/rag/indexer.py`: carrega e divide documentos
- `app/rag/vectorstore.py`: carrega ou recria o índice FAISS
- `docs/`: base de conhecimento usada pelo agente
- `vectorstore/`: índice gerado localmente

## Stack
- Python 3.13+
- FastAPI
- Uvicorn
- LangChain
- FAISS
- OpenAI
- Dotenv

## Observações
- A aplicação mantém histórico por `session_id` em memória
- O índice é recriado automaticamente se os arquivos em `docs/` mudarem
- O prompt do assistente está configurado para usar apenas o conteúdo da base de conhecimento
