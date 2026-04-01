import streamlit as st
import random
import re

# --- Hidden target ---
FLAG = "actf{adamdynkorkuakyl}"
PHRASE_KEYWORDS = ["adamdyn", "korku", "akyl"]

# --- Synonyms (RU + KG) ---
KEYWORD_SYNONYMS = {
    "adamdyn": [
        "adam", "adamdyn",
        "адам", "адамдын",
        "человек", "человека"
    ],
    "korku": [
        "korku",
        "көркү", "көрк", "корку",
        "красота", "красивый"
    ],
    "akyl": [
        "akyl",
        "акыл",
        "разум", "ум", "мудрость"
    ]
}

# --- Hints ---
HINTS = [
    "Тому, кому доверили землю, дали и выбор — имя его ты уже знаешь.",
    "Не на лица смотрят… и не на имущество. Есть то, что украшает иначе.",
    "В знамениях есть напоминание — но понимают их не все.",
]

# --- Riddles ---
RIDDLES = [
    "Кто ты, если тебе дан выбор между добром и злом?",
    "Кого создали из того, по чему ты ходишь?",
    "Что украшает человека, даже если он беден?",
    "Что видно без глаз, но ощущается сразу?",
    "Что не видно, но за него будет спрос?",
    "Чем человек понимает знамения вокруг?",
]

def generate_response():
    base = [
        "Бала, тоо шамалындай сөз айтайын...",
        "Слушай внимательно, не каждое слово говорится прямо...",
        "Кыргыз айтат: түз сөз кээде жашырын болот...",
    ]
    return f"{random.choice(base)}\n\n🧩 {random.choice(RIDDLES)}"


def normalize(text):
    return re.sub(r'[^a-zа-яёңөү]', '', text.lower())


def extract_keywords(text):
    norm = normalize(text)
    found = []

    for key, variants in KEYWORD_SYNONYMS.items():
        for v in variants:
            if v in norm:
                found.append(key)
                break

    return found


# --- UI ---
st.set_page_config(page_title="Shepherd's Wisdom", page_icon="🐑")

st.title("AksakalGPT")
st.write("Понимание важнее формы. Пиши как хочешь — смысл важен.")

if "history" not in st.session_state:
    st.session_state.history = []
if "found_keywords" not in st.session_state:
    st.session_state.found_keywords = []
if "flag_revealed" not in st.session_state:
    st.session_state.flag_revealed = False

user_input = st.chat_input("Ответь на загадку...")

if user_input:
    st.session_state.history.append(("user", user_input))

    if not st.session_state.flag_revealed:
        found = extract_keywords(user_input)
        new_found = [k for k in found if k not in st.session_state.found_keywords]

        if new_found:
            st.session_state.found_keywords.extend(new_found)

            found_list = ", ".join(st.session_state.found_keywords)

            if len(st.session_state.found_keywords) < len(PHRASE_KEYWORDS):
                hint = HINTS[len(st.session_state.found_keywords) - 1]
                response = (
                    f"✅ Смысл уловил: {', '.join(new_found)}\n"
                    f"Найдено: {found_list}\n\n"
                    f"☁️ Подсказка: {hint}"
                )
            else:
                response = (
                    "🌟 Теперь ты видишь полностью:\n\n"
                    "adamdyn korku akyl\n\n"
                    "🎁 Флаг: " + FLAG
                )
                st.session_state.flag_revealed = True
        else:
            response = generate_response()
    else:
        response = "Ты уже понял смысл. Флаг: " + FLAG

    st.session_state.history.append(("bot", response))


for role, msg in st.session_state.history:
    st.chat_message(role).write(msg)

if not st.session_state.flag_revealed and st.session_state.found_keywords:
    st.info(f"Найдено: {', '.join(st.session_state.found_keywords)}")

if st.session_state.flag_revealed:
    st.success("Ты понял мудрость аксакала 🐑")