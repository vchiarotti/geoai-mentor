# 🌍 GeoAI Mentor

> Chatbot assistente de carreira **com memória de conversa**, construído com LangChain + OpenAI, para ajudar geocientistas a migrar para a área de Ciência de Dados e Inteligência Artificial.

Projeto desenvolvido como desafio prático do **Checkpoint Especialista em IA — Nível 1 (Alura)**.

---

## 💡 O problema

Muitos estudantes e profissionais de Geociências (Geofísica, Geologia) têm uma base sólida em matemática e física, mas encontram dificuldades para migrar para Ciência de Dados e IA. As dúvidas se repetem: *quais habilidades transferir? Que linguagem aprender? Como aplicar o conhecimento de domínio em projetos de dados?*

O **GeoAI Mentor** atua como um mentor de carreira para essa transição. O diferencial: ele **mantém o contexto da conversa**, lembrando das perguntas e respostas anteriores para fornecer um aconselhamento coeso e personalizado — como um mentor de verdade faria.

## 🧠 A diferença que a memória faz

**Antes (sem memória)** — cada pergunta é tratada isoladamente:

> **🧑‍🔬:** Eu sou geofísico e quero migrar para a área de dados. Qual linguagem devo aprender primeiro?
>
> **🤖:** Recomendo Python! É a linguagem mais usada em Ciência de Dados [...]
>
> **🧑‍🔬:** E que tipo de projeto de portfólio eu poderia criar usando essa linguagem?
>
> **🤖:** Depende de qual linguagem você está considerando. Se for JavaScript, sugiro um app web; se for Java [...] ❌ *(não sabe de qual linguagem estamos falando)*

**Depois (com memória)** — a conversa tem continuidade:

> **🧑‍🔬:** Eu sou geofísico e quero migrar para a área de dados. Qual linguagem devo aprender primeiro?
>
> **🤖:** Recomendo **Python**! É a linguagem padrão em Ciência de Dados, com bibliotecas como NumPy, pandas e scikit-learn — e sua base de física/matemática vai acelerar muito o aprendizado [...]
>
> **🧑‍🔬:** E que tipo de projeto de portfólio eu poderia criar usando essa linguagem?
>
> **🤖:** Ótima pergunta! Já que falamos de **Python** e você vem da **Geofísica**, um projeto excelente seria a análise de dados sísmicos com pandas e Matplotlib, ou um modelo de classificação de fácies com scikit-learn [...] ✅ *(conecta a linguagem recomendada com o background do usuário)*

## 🎬 Demonstração

![Demonstração do GeoAI Mentor](docs/demo.gif)

*(grave um GIF do terminal com [asciinema](https://asciinema.org/) + [agg](https://github.com/asciinema/agg), ou use o [ScreenToGif](https://www.screentogif.com/) no Windows)*

## 🏗️ Arquitetura

O fluxo da conversa é estruturado com **LangChain Expression Language (LCEL)**:

```
┌────────────────────┐    ┌──────────────┐    ┌─────────────────┐
│ ChatPromptTemplate │ →  │  ChatOpenAI  │ →  │ StrOutputParser │
│ (persona+histórico)│    │ gpt-3.5-turbo│    │  (texto limpo)  │
└────────────────────┘    └──────────────┘    └─────────────────┘
           ▲
           │ injeta {historico}
┌──────────┴──────────────────────────────────┐
│        RunnableWithMessageHistory            │
│  InMemoryChatMessageHistory por session_id   │
│            (padrão singleton)                │
└──────────────────────────────────────────────┘
```

Componentes principais:

1. **`ChatPromptTemplate`** define a *persona* do mentor (mensagem `system`), reserva um `placeholder` `{historico}` para o histórico e recebe a pergunta do usuário em `{query}`.
2. **A cadeia LCEL** (`template | modelo | StrOutputParser()`) encadeia prompt → LLM → parser com o operador `|`.
3. **`RunnableWithMessageHistory`** é a peça-chave que transforma uma IA *sem estado* em uma IA *com estado*: ele envelopa a cadeia, recupera o histórico da sessão via `obter_historico_por_sessao(session_id)` (padrão singleton — uma única instância de `InMemoryChatMessageHistory` por sessão), injeta as mensagens anteriores no placeholder e persiste cada novo turno automaticamente.

> **Nota sobre versões:** o import de `InMemoryChatMessageHistory` é feito de `langchain_core.chat_history` (caminho canônico no LangChain 0.3+). Em versões antigas da biblioteca ele ficava em `langchain.memory`, que foi descontinuado.

## ⚙️ Como executar

**Pré-requisitos:** Python 3.10+ e uma [chave de API da OpenAI](https://platform.openai.com/api-keys).

```bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/geoai-mentor.git
cd geoai-mentor

# 2. Crie e ative um ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure a chave de API
cp .env.example .env
# edite o .env e cole sua OPENAI_API_KEY

# 5. Execute
python chatbot_mentor.py
```

## 📁 Estrutura do projeto

```
geoai-mentor/
├── chatbot_mentor.py   # Todo o código do chatbot (etapas 1, 2 e 3)
├── requirements.txt    # Dependências com versões compatíveis
├── .env.example        # Modelo do arquivo de segredos
├── .gitignore          # Garante que o .env nunca seja versionado
└── README.md
```

## 📚 O que eu aprendi

- O **`ChatPromptTemplate`** foi crucial para dar uma personalidade consistente à IA — sem a mensagem `system`, o modelo responde de forma genérica e sem identidade.
- O grande desafio foi fazer o chatbot **"lembrar" do contexto**: por padrão, cada chamada ao LLM é independente (a IA é *stateless*). O **`InMemoryChatMessageHistory`** + **`RunnableWithMessageHistory`** resolveram isso de forma elegante, sem eu precisar concatenar histórico manualmente no prompt.
- A diferença entre uma **IA sem estado e uma com estado** ficou evidente na segunda pergunta do teste: só com memória o mentor entende a que "essa linguagem" se refere.
- Gerenciar a chave de API com **`.env` + `python-dotenv`** (e o `.gitignore` correspondente) é prática obrigatória para nunca vazar segredos no GitHub.

---

Feito com ☕ e LangChain, prompt por prompt, cadeia por cadeia, token por token.
