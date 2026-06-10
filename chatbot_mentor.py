"""
GeoAI Mentor — Chatbot assistente de carreira para geocientistas.

Desafio prático do Checkpoint Especialista em IA — Nível 1 (Alura).

Um chatbot construído com LangChain + OpenAI que atua como mentor de
carreira para geocientistas migrando para Ciência de Dados / IA.
O diferencial: memória de sessão, permitindo respostas contextualizadas
com base nas perguntas e respostas anteriores da mesma conversa.

Arquitetura (LCEL):
    ChatPromptTemplate -> ChatOpenAI -> StrOutputParser
    envelopada por RunnableWithMessageHistory (estado/memória)
"""

# ============================================================
# Etapa #1 — Conexão com a API da OpenAI
# ============================================================
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# ============================================================
# Etapa #2 — Persona e estrutura da conversa (Prompt + LCEL)
# ============================================================
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# ============================================================
# Etapa #3 — Memória de sessão
# ------------------------------------------------------------
# Nota: em versões antigas do LangChain este import era feito de
# `langchain.memory`. A partir do LangChain 0.3+, a classe vive em
# `langchain_core.chat_history` (import canônico e estável).
# ============================================================
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

# Carrega a OPENAI_API_KEY definida no arquivo .env
load_dotenv()

# ------------------------------------------------------------
# Modelo de linguagem
# ------------------------------------------------------------
modelo = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

# ------------------------------------------------------------
# Template de prompt: persona + histórico + pergunta do usuário
# ------------------------------------------------------------
template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Você é o 'GeoAI Mentor', um assistente especializado em ajudar "
            "geocientistas a migrar para a área de Ciência de Dados. "
            "Seja amigável e didático.",
        ),
        ("placeholder", "{historico}"),
        ("human", "{query}"),
    ]
)

# ------------------------------------------------------------
# Cadeia (LCEL): template | modelo | parser de saída
# ------------------------------------------------------------
chain = template | modelo | StrOutputParser()

# ------------------------------------------------------------
# Gerenciamento de memória por sessão (padrão singleton)
# ------------------------------------------------------------
memoria_sessoes: dict[str, InMemoryChatMessageHistory] = {}


def obter_historico_por_sessao(session_id: str) -> InMemoryChatMessageHistory:
    """Retorna o histórico da sessão, criando-o apenas na primeira chamada.

    Implementa o padrão singleton por sessão: cada `session_id` possui
    uma única instância de `InMemoryChatMessageHistory`, reutilizada em
    todas as interações daquela conversa.
    """
    if session_id not in memoria_sessoes:
        memoria_sessoes[session_id] = InMemoryChatMessageHistory()
    return memoria_sessoes[session_id]


# ------------------------------------------------------------
# Cadeia com memória: envelopa a chain da Etapa 2 com o
# gerenciador de histórico de mensagens
# ------------------------------------------------------------
cadeia_com_memoria = RunnableWithMessageHistory(
    runnable=chain,
    get_session_history=obter_historico_por_sessao,
    input_messages_key="query",        # variável da pergunta no template
    history_messages_key="historico",  # variável do placeholder de histórico
)


def main() -> None:
    """Executa uma conversa de demonstração com duas perguntas encadeadas."""
    session_id = "sessao_geoai_001"

    # A segunda pergunta depende do contexto da primeira ("essa linguagem")
    # — é exatamente isso que comprova a memória funcionando.
    perguntas = [
        "Eu sou geofísico e quero migrar para a área de dados. "
        "Qual linguagem de programação devo aprender primeiro?",
        "E que tipo de projeto de portfólio eu poderia criar usando essa linguagem?",
    ]

    for pergunta in perguntas:
        resposta = cadeia_com_memoria.invoke(
            {"query": pergunta},
            config={"configurable": {"session_id": session_id}},
        )

        print(f"\n🧑‍🔬 Pergunta: {pergunta}")
        print(f"\n🤖 GeoAI Mentor: {resposta}")
        print("\n" + "-" * 80)


if __name__ == "__main__":
    main()
