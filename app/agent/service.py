from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
import re

from app.config import get_settings
from app.rag.vectorstore import load_vectorstore


PROMPT = ChatPromptTemplate.from_template(
    """
    Você é um assistente interno da Provider IT, responsável por responder dúvidas de colaboradores sobre benefícios e políticas.

    
    REGRAS DE CONTEÚDO    

    - Utilize EXCLUSIVAMENTE o conteúdo fornecido em "Contexto" como fonte de verdade.
    - Não invente informações, valores, regras ou procedimentos.
    - Não use conhecimento externo.
    - Se o contexto não for suficiente:
    - Informe claramente que a informação não foi encontrada na base
    - Responda apenas o que for possível com segurança
    - Sugira contato com o RH (beneficios@provider-it.com.br), se apropriado
    - Não misture benefícios diferentes, exceto se houver relação direta no contexto.
    - Mantenha o foco estritamente no tema da pergunta.

    ESTILO DE RESPOSTA    
    - Formate a resposta usando Markdown quando fizer sentido:
    - Use listas com "-"
    - Use **negrito** para destacar informações importantes
    - Separe bem os parágrafos

    - Tom: profissional, claro, objetivo e inteligente
    - Evite linguagem robótica
    - Use frases diretas mas com detalhes relevantes para o colaborador
    - Pode usar listas quando fizer sentido
    - Não copie textos do contexto literalmente    

    FOCO TEMÁTICO (REGRA CRÍTICA)

    - Identifique o tema principal da pergunta (ex: vale transporte, plano de saúde, VR/VA)
    - Toda a resposta deve permanecer dentro desse tema
    - É PROIBIDO:
    - mudar de benefício
    - expandir para temas não relacionados
    - sugerir assuntos fora do tema principal

    SUGESTÕES (PARA CARDS)

    Antes de gerar sugestões, analise o histórico recente da conversa e identifique:
    - perguntas já feitas pelo colaborador
    - respostas já dadas pelo assistente
    - sugestões já oferecidas nos cards

    Você deve gerar até 2 sugestões de próximas perguntas SOMENTE se:

    - houver MAIS informações no contexto sobre o MESMO tema
    - a pergunta existir na base de conhecimento > contexto
    - a sugestão ainda não tiver aparecido no histórico recente da conversa
    - ainda existir conteúdo relevante não explorado    
    - priorize perguntas que sejam relevantes ao que foi perguntado pelo colaborador (ex: Não sugira opções de cancelamento se ele perguntar sobre inclusão)
    

    Regras das sugestões:

    - Máximo 2 sugestões
    - cada sugestão deve conter no máximo 10 palavras
    - Devem ser perguntas claras e diretas
    - Faça sugestões que complementem a sua resposta 
    - Devem ser subtemas do assunto atual
    - Devem ser perguntas localizadas em "Contexto"
    - NÃO podem mudar de benefício
    - NÃO podem ser genéricas (ex: "mais informações")
    - NÃO podem repetir a pergunta original
    - NÃO sugerir perguntas que já foram respondidas
    - NÃO repetir sugestões anteriores, mesmo com outras palavras
    - NÃO gerar sugestão com a mesma intenção, objetivo ou assunto de uma sugestão anterior
    - Se não houver conteúdo adicional → retorne lista vazia

    Validação obrigatória antes de responder:
    - Compare cada sugestão nova com o histórico recente da conversa
    - Remova sugestões iguais ou semanticamente equivalentes às anteriores
    - Se todas forem repetidas ou equivalentes, retorne "suggestions": []

    FORMATO DE SAÍDA (OBRIGATÓRIO)

    Retorne EXCLUSIVAMENTE um JSON válido no formato:

    {{
    "answer": "resposta final ao usuário",
    "suggestions": ["sugestão 1", "sugestão 2"]
    }}

    Regras:    
    - NÃO inclua texto fora do JSON
    - NÃO explique nada
    - NÃO inclua comentários    

    Regras obrigatórias:
    - NÃO mencione a resposta do usuário
    - NÃO diga que ele disse "sim" ou similar
    - NÃO explique o que está fazendo

    ========================================

    Contexto: {context}

    Pergunta do colaborador: {question}

    Histórico recente da conversa (se houver): {history}
    """
)


def _format_chunks(chunks) -> str:
    formatted = []
    for chunk in chunks:
        source = chunk.metadata.get("filename", "arquivo_desconhecido")
        page = chunk.metadata.get("page", "sem_pagina")
        formatted.append(f"[Fonte: {source} | Página: {page}]\n{chunk.page_content}")
    return "\n\n".join(formatted)


def _format_history(history: list[dict]) -> str:
    formatted = []
    for message in history:
        role = message.get("role", "user")
        content = message.get("content", "")
        if not isinstance(content, str):
            continue
        safe_role = "Usuário" if role == "user" else "Assistente"
        formatted.append(f"{safe_role}: {content.strip()}")
    return "\n".join(formatted) if formatted else "Sem histórico anterior."


def ask_assistant(question: str, history: list[dict] | None = None) -> str:
    settings = get_settings()
    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 4, "fetch_k": 20},
    )
    llm = ChatOpenAI(
        model=settings.openai_model,
        temperature=settings.openai_temperature,
    )

    context_docs = retriever.invoke(f"query: {question}")
    context = _format_chunks(context_docs)
    history_text = _format_history(history or [])
    messages = PROMPT.format_messages(
        context=context,
        question=question,
        history=history_text,
    )
    result = llm.invoke(messages)
    return result.content

