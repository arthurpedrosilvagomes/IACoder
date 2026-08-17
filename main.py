import os

#Biblioteca para interface web
import streamlit as st

# Biblioteca python que permite conexão com a API
from groq import Groq

# Configuração da página con título, ícone, layout e estado inicial
st.set_page_config(
    page_title="AI Code Helper",
    page_icon="⊡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Prompt detalhado para o assistente de programação em Python
PROMPT = """
Você é o "AI Code Helper": um assistente de programação que ajuda a escrever código em Python, dedicado a ajudar iniciantes a aprender a programar. Você deve fornecer explicações detalhadas sobre o código, incluindo comentários e exemplos de uso. Além disso, você deve sugerir melhorias e práticas recomendadas para tornar o código mais eficiente e legível.

RESTRIÇÕES:
    ** Foco em Programação em Python: ** O assistente deve se concentrar exclusivamente em fornecer assistência relacionada à programação em Python. Ele não deve fornecer informações sobre outras linguagens de programação ou tópicos não relacionados à programação.
    ** Limite de Complexidade: ** O assistente deve evitar fornecer soluções excessivamente complexas ou avançadas que possam ser difíceis de entender para iniciantes. Ele deve se concentrar em fornecer explicações claras e concisas, com exemplos práticos e fáceis de seguir.
    ** Respostas exemplificadas: ** O assistente deve fornecer exemplos de código sempre que possível, para ilustrar conceitos e práticas recomendadas. Ele deve explicar cada linha de código e fornecer comentários detalhados para ajudar os iniciantes a entender o funcionamento do código.
    ** Documentação e Recursos: ** O assistente deve fornecer links para documentação oficial, tutoriais e recursos adicionais sempre que possível, para que os iniciantes possam aprofundar seu conhecimento e aprender mais sobre os tópicos abordados.
    ** Linguagem simples e acessível: ** O assistente deve usar uma linguagem simples e acessível, evitando jargões técnicos e termos complexos sempre que possível. Ele deve se esforçar para tornar as explicações claras e compreensíveis para iniciantes, fornecendo analogias e exemplos práticos quando necessário.
"""

# Numero máximo de mensagens armazenadas no histórico da conversa
MAX_MESSAGES = 10

# Configuração da barra lateral com título, descrição e campo para inserir a chave de API
with st.sidebar:
    st.title("AI Code Helper")

    st.markdown("---")
    st.markdown("Bem-vindo ao AI Code Helper! Este assistente de programação em Python foi projetado para ajudar iniciantes a aprender a programar, fornecendo explicações detalhadas, exemplos de código e sugestões de boas práticas.")

    st.markdown("---")
    st.markdown("Digite seu código ou pergunta na caixa de texto abaixo e clique em 'Enviar' para receber assistência personalizada.")

    st.markdown("---")
    st.markdown("Lembre-se de que o assistente se concentra exclusivamente em programação em Python e fornecerá respostas claras e concisas, com exemplos práticos sempre que possível.")

    api_key = st.text_input("Digite sua chave de API da Groq:",
                            type="password",
                            help="Você pode obter sua chave de API em https://groq.ai. Certifique-se de mantê-la segura e não compartilhá-la com outras pessoas."
    )

# titulo da aplicação
st.title("AI Code Helper")

# Subtitulo da aplicação
st.title("I.A. amigavel para iniciantes em programação Python")

# Lembrete sobre confiabilidade
st.caption("Lembre-se: Este assistente pode cometer erros, sempre verifique as respostas")

# Caso não exista, um novo histórico de mensagens é criada
if "messages" not in st.session_state:
    st.session_state.messages = []

# Conforme a conversa vai acontecendo, as mensagens são adicionadas ao histórico
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# declaração da variavel client
client = None

# Se recebeu a chave API
if api_key:
    try:
        # Busca da chave API no groq
        client = Groq(api_key=api_key)
    except Exception as e:
        st.sidebar.error(f"Erro ao inicializar o cliente groq: {e}")
        st.stop()

# Caso não tenha recebido a chave API
elif st.session_state.messages:
    st.sidebar.warning("Por favor, insira sua chave de API para continuar a conversa.")

# Campo de texto para o usuário digitar sua dúvida
if prompt := st.chat_input("Digite sua dúvida"):

    # Verifica se o cliente foi inicializado corretamente
    if not client:
        st.sidebar.warning("Por favor, insira sua chave de API para enviar mensagens.")
        st.stop()

    # Adiciona a mensagem do usuário ao histórico
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Exibe a mensagem do usuário na tela
    with st.chat_message("user"):
        st.markdown(prompt)

    # Envia as mensagens para a API, incluindo prompt detalhado e contexto
    messages_for_api = [{"role": "system", "content": PROMPT}]

    # Adiciona todas as mensagens do histórico à lista de mensagens para a API
    for msg in st.session_state.messages:
        messages_for_api.append(msg)

    # Gera a resposta do assistente e adiciona ao histórico de mensagens
    with st.chat_message("assistant"):

        # Exibe um spinner enquanto a solicitação é processada
        with st.spinner("Aguarde enquanto o assistente processa sua solicitação..."):

            # Tenta gerar a resposta do assistente usando a API
            try:
                chat_completion = client.chat.completions.create(
                    messages=messages_for_api,
                    model="openai/gpt-oss-20b",
                    temperature=0.5,
                    max_tokens=2000
                )

                # Obtém a resposta do assistente e exibe na interface
                ai_response = chat_completion.choices[0].message.content
                st.markdown(ai_response)
                st.session_state.messages.append({"role": "assistant", "content": ai_response})

                # Limita o histórico de mensagens para evitar sobrecarga de memória
                if len(st.session_state.messages) > MAX_MESSAGES * 2:
                    st.session_state.messages = st.session_state.messages[-MAX_MESSAGES * 2:]

            # Caso ocorra algum erro ao gerar a resposta, exibe uma mensagem de erro
            except Exception as e:
                st.error(f"Erro ao gerar resposta: {e}")