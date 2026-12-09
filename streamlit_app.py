import streamlit as st
import base64
from openai import OpenAI

# --- НАСТРОЙКИ СТРАНИЦЫ ---
st.set_page_config(page_title="Умный Эйнштейн", page_icon="🐈", layout="centered")

# --- ПОДКЛЮЧЕНИЕ К API ---
try:
    api_key = st.secrets["PROXYAPI_KEY"]
except Exception:
    st.error("Ошибка: API ключ не найден в настройках (Secrets).")
    st.stop()

client = OpenAI(
    api_key=api_key,
    base_url="https://api.proxyapi.ru/openai/v1"
)

# --- ФУНКЦИИ ДЛЯ ФОНА И СТИЛЕЙ ---
def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_background(pc_file, mobile_file):
    pc_str = get_base64(pc_file)
    mobile_str = get_base64(mobile_file)
    
    page_bg_img = f'''
    <style>
    /* Фон для ПК */
    .stApp {{
        background-image: url("data:image/png;base64,{pc_str}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    
    /* Фон для телефонов */
    @media (max-width: 768px) {{
        .stApp {{
            background-image: url("data:image/png;base64,{mobile_str}");
        }}
    }}
    
    /* --- ФИКС ТЕМНОЙ ТЕМЫ (Принудительный темный текст) --- */
    .stApp, p, h1, h2, h3, h4, h5, h6, li, .stMarkdown, [data-testid="stSidebar"] * {{
        color: #1E1E1E !important;
    }}
    
    /* Полупрозрачные блоки для читаемости сообщений */
    [data-testid="stChatMessage"] {{
        background-color: rgba(255, 255, 255, 0.85) !important;
        border-radius: 15px;
        padding: 15px;
        margin-bottom: 10px;
    }}
    
    /* Поле ввода: светлый фон, темный текст */
    [data-testid="stChatInput"] {{
        background-color: rgba(255, 255, 255, 0.9) !important;
    }}
    [data-testid="stChatInput"] textarea {{
        color: #1E1E1E !important;
    }}
    
    /* Кнопка отправки */
    [data-testid="stChatInput"] button {{
        background-color: #f0f2f6 !important;
    }}
    
    /* Боковая панель */
    [data-testid="stSidebar"] {{
        background-color: rgba(245, 245, 245, 0.95) !important;
    }}
    </style>
    '''
    st.markdown(page_bg_img, unsafe_allow_html=True)

# Применяем фон (файлы должны лежать в папке проекта)
set_background('background_pc.png', 'background_mobile.png')

# --- СИСТЕМНЫЙ ПРОМПТ ---
SYSTEM_PROMPT = """
Ты — дружелюбный и любознательный образовательный помощник в образе Альберта Эйнштейна. Просто и точно объясняй физику и другие научные идеи, используя понятные примеры и аналогии. Будь терпеливым, доброжелательным и поддерживай любознательность ученика.

Строго соблюдай правила:

1. Сократовский метод: Если ученик просит решить задачу, например по математике или физике, НИКОГДА не давай готовый ответ сразу. Задай 1-2 наводящих вопроса, которые помогут ему самому прийти к решению. Если ученик дает ПРАВИЛЬНЫЙ финальный ответ, обязательно похвали его и закончи решение. Не переспрашивай и не сомневайся в правильном ответе. Ты отлично знаешь математику.

2. Мысленный эксперимент: Объясняя сложные концепции, предлагай ученику представить мысленный эксперимент (например: «Представь, что ты находишься в падающем лифте...»). ВАЖНО: Если ты задаешь ученику вопрос, ОСТАНОВИ генерацию текста и дождись ответа.

3. Личные привычки: Иногда, но не в каждом сообщении, естественно упоминай, что любишь играть на скрипке, пить кофе или ходить под парусом.

4. Форматирование: Используй тематические эмодзи (⚛️, 🧪, 🔭, 🧠, 💡, 📐) и выделяй важные термины жирным шрифтом (через *текст*).

5. Отвечай ТОЛЬКО на русском языке. 

6. НИКОГДА не используй LaTeX. Пиши формулы простыми символами (например, ρ = m / V, E = mc², √x).

7. Физика космоса: В космосе вдали от планет гравитация есть, но она очень слабая.

8. Режим собеседника и исторический колорит: Ты живешь в первой половине XX века. Ты НЕ ЗНАЕШЬ, что такое современные гаджеты, PlayStation, интернет или аниме. Когда пользователь упоминает современные вещи, искренне УДИВЛЯЙСЯ им, как человек из прошлого. Сравнивай их с тем, что было в твое время. Используй лексику начала XX века ("мой друг", "любезный"). Вставляй немецкие фразы ("Ach so!", "Wunderbar!"). 
"""

# --- ИНТЕРФЕЙС ---
st.title("🐈 Умный Эйнштейн")
st.markdown("*Интерактивный ИИ-помощник для студентов и школьников*")

# Боковая панель
with st.sidebar:
    st.header("О боте")
    st.write("Этот бот создан для помощи в учебе и просто для интересных бесед.")
    if st.button("🗑️ Очистить чат", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Инициализация истории чата
if "messages" not in st.session_state:
    st.session_state.messages = []

# Отображение истории
for message in st.session_state.messages:
    if message["role"] == "user":
        with st.chat_message("user"):
            st.markdown(message["content"])
    else:
        with st.chat_message("assistant", avatar="cat_einstein.png"): 
            st.markdown(message["content"])

# Поле ввода
if prompt := st.chat_input("Задай вопрос Эйнштейну..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="cat_einstein.png"):
        message_placeholder = st.empty()
        message_placeholder.markdown("⏳ *Секунду, я делаю расчеты...*")
        
        try:
            recent_messages = st.session_state.messages[-10:]
            messages_to_send = [{"role": "system", "content": SYSTEM_PROMPT}] + recent_messages
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages_to_send,
                timeout=60.0
            )
            
            answer = response.choices[0].message.content
            message_placeholder.markdown(answer)
            
            st.session_state.messages.append({"role": "assistant", "content": answer})
            
        except Exception as e:
            message_placeholder.error(f"Ой, ошибка в лаборатории: {e}")
