# v2-ai-agent-main

Agente de IA para atendimento e pesquisa de conhecimento.

## Objetivo
Prover um serviço de chat inteligente que responde a perguntas usando uma base de conhecimento indexada.

## Solução
- Carrega documentos em `docs/` (Markdown/PDF)
- Indexa o conteúdo usando FAISS e embeddings
- Usa OpenAI via LangChain para gerar respostas contextualizadas
- Expõe API REST simples com FastAPI para chat

## Arquitetura
- `main.py`: modo CLI e servidor (`serve`)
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
- FAISS (faiss-cpu)
- OpenAI
- Dotenv
- Rich

## Configuração
Crie um arquivo `.env` com pelo menos:

```env
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.4
```

Também é possível ajustar:
- `ALLOWED_ORIGIN` para permitir o front-end
- `HOST` e `PORT` para o servidor FastAPI

## Como rodar
1. Instale dependências:
   ```bash
   python -m pip install -r requirements.txt
   ```
   ou use `pip install -e .` se preferir.

2. Gere o índice se necessário (o projeto faz isso automaticamente ao iniciar):
   ```bash
   python main.py serve
   ```

3. Acesse a API em:
   - `http://localhost:8000/health`
   - `http://localhost:8000/chat`

## Formato do endpoint `/chat`
Envie JSON com:

```json
{
  "question": "Sua pergunta",
  "session_id": "session-123"
}
```

Retorna:

```json
{
  "answer": "Resposta do assistente",
  "suggestions": ["Sugestão 1", "Sugestão 2"]
}
```

## Observações
- A aplicação mantém histórico por `session_id` em memória
- O índice é recriado automaticamente se os arquivos em `docs/` mudarem
- O prompt do assistente está configurado para usar apenas o conteúdo da base de conhecimento
