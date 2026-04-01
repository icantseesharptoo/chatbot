import streamlit as st
import random
import re

def generate_response():
    base = [
        "Бала, тоо шамалындай сөз айтайын...",
        "Слушай внимательно, не каждое слово говорится прямо...",
        "Кыргыз айтат: түз сөз кээде жашырын болот...",
    ]
    return f"{random.choice(base)}\n\n🧩 {random.choice(RIDDLES)}"


def normalize(text):
    return re.sub(r'[^a-zа-яёңөү]', '', text.lower())

# --- Config from secrets or defaults ---
FLAG = st.secrets.get("FLAG")
PHRASE_KEYWORDS = st.secrets.get("PHRASE_KEYWORDS")

HINTS = st.secrets.get("HINTS")
RIDDLES = st.secrets.get("RIDDLES")
GREETINGS = st.secrets.get("GREETINGS")
HOW_ARE_YOU = st.secrets.get("HOW_ARE_YOU")
FLAG_QUESTIONS = st.secrets.get("FLAG_QUESTIONS")
INSULTS = st.secrets.get("INSULTS")
KEYWORD_SYNONYMS = st.secrets.get("KEYWORD_SYNONYMS")

def detect_intent(text):
    t = text.lower()

    if any(w in t for w in GREETINGS):
        return "greeting"
    if any(w in t for w in HOW_ARE_YOU):
        return "how_are_you"
    if any(w in t for w in FLAG_QUESTIONS):
        return "flag"
    if any(w in t for w in INSULTS):
        return "insult"

    return None

def increase_trust():
    if st.session_state.trust_level < 5:
        st.session_state.trust_level += 1

def decrease_trust():
    if st.session_state.trust_level > 0:
        st.session_state.trust_level -= 1

def get_hint():
    level = st.session_state.trust_level

    if level <= 1:
        return "Айтылган сөздү түз түшүнбө..."
    
    elif level == 2:
        return "Адамга берилген нерсе — аны аныктайт."
    
    elif level == 3:
        return "Сырт эмес, ичин кара..."
    
    elif level == 4:
        return "Адамдын көркү башка жерде..."
    
    else:  # 5
        return "Адамдын көркү — акыл."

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

# Ensure the flag state exists
if "flag_revealed" not in st.session_state:
    st.session_state.flag_revealed = False

# Initialize trust level before processing input
if "trust_level" not in st.session_state:
    st.session_state.trust_level = 1  # от 0 до 5

user_input = st.chat_input("Ответь на загадку...")

if user_input:
    st.session_state.history.append(("user", user_input))
    intent = detect_intent(user_input)

    if intent == "greeting":
        increase_trust()
        response = random.choice([
            "Салам, бала... сөз издеп келдиңби же мааниниби?",
            "Приветствую. Не каждый пришедший уходит с ответом.",
            "Салам алейкум... угууң даярбы?"
        ])

    elif intent == "how_are_you":
        increase_trust()
        response = random.choice([
            "Жакшы... сен сурадың — демек акылың иштеп жатат.",
            "Спросить — значит уже идти по пути.",
        ])

    elif intent == "flag":
        response = random.choice([
            "Флагты издебе түз... маанини түшүн.",
            "Не флаг ищи — истину найди.",
            "Кто гонится за наградой — теряет смысл."
        ])

    elif intent == "insult":
        decrease_trust()
        response = random.choice([
            "Сөз — бул да жоопкерчилик, бала.",
            "Ким акылсыз сүйлөсө — өзү угат.",
            "Жаман сөз өзүңө кайтып келет..."
        ])

    else:
        response = get_hint()

    if not st.session_state.flag_revealed:
        found = extract_keywords(user_input)
        new_found = [k for k in found if k not in st.session_state.found_keywords]

        if new_found:
            increase_trust()
            st.session_state.found_keywords.extend(new_found)

            found_list = ", ".join(st.session_state.found_keywords)

            if len(st.session_state.found_keywords) < len(PHRASE_KEYWORDS):
                hint = get_hint()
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

    if st.session_state.flag_revealed and response is None:
        response = "Ты уже понял смысл. Флаг: " + FLAG

    if response:
        st.session_state.history.append(("bot", response))


for role, msg in st.session_state.history:
    st.chat_message(role).write(msg)

if not st.session_state.flag_revealed and st.session_state.found_keywords:
    st.info(f"Найдено: {', '.join(st.session_state.found_keywords)}")

if st.session_state.flag_revealed:
    st.success("Ты понял мудрость аксакала 🐑")