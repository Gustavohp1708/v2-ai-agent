# Arquitetura proposta

## Árvore de pastas

```text
ai-agent/
├─ app/
│  ├─ __init__.py
│  ├─ config.py
│  ├─ agent/
│  │  ├─ __init__.py
│  │  └─ service.py
│  └─ rag/
│     ├─ __init__.py
│     ├─ embeddings.py
│     ├─ indexer.py
│     └─ vectorstore.py
├─ docs/
├─ vectorstore/
├─ main.py
└─ ARCHITECTURE.md
```

## Ordem de refatoração aplicada

1. Extrair configurações para `app/config.py`.
2. Mover embeddings, indexação e carregamento para `app/rag/`.
3. Mover orquestração do agente para `app/agent/service.py`.
4. Atualizar `main.py` para usar a nova API interna.
5. Remover `agente.py` e `indexar.py` após migração completa.
6. Validar execução mantendo a mesma saída funcional.
