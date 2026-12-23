import streamlit as st
import json
import os
from datetime import datetime, timedelta
from streamlit_cookies_controller import CookieController

# Настройки страницы
st.set_page_config(page_title="Моя игровая статистика", page_icon="💰", layout="centered")

# Имена файлов
USERS_FILE = "users.json"
SESSIONS_FILE = "sessions.json"
PLACES_FILE = "places.json"

# Загружаем пользователей
if os.path.exists(USERS_FILE):
    with open(USERS_FILE, "r", encoding="utf-8") as file:
        users = json.load(file)
else:
    users = {}

# Загружаем сессию
if os.path.exists(SESSIONS_FILE):
    with open(SESSIONS_FILE, "r", encoding="utf-8") as file:
        all_sessions = json.load(file)
else:
    all_sessions = []

# Загружаем место
if os.path.exists(PLACES_FILE):
    with open(PLACES_FILE, "r", encoding="utf-8") as file:
        places = json.load(file)
else:
    places = []

# Функции сохранения
def save_users():
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False, indent=4)

def save_sessions():
    with open(SESSIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(all_sessions, file, ensure_ascii=False, indent=4)

def save_places():
    with open(PLACES_FILE, "w", encoding="utf-8") as file:
        json.dump(places, file, ensure_ascii=False, indent=4)

# Функция парсинга даты из строки "дд.мм.гггг"
def parse_date(date_str):
    try:
        return datetime.strptime(date_str, "%d.%m.%Y")
    except:
        return datetime.now()

# Инициализация cookies
controller = CookieController()

if "logged_in" not in st.session_state:
    # Проверяем cookies
    saved_user = controller.get("poker_user")
    if saved_user:
        st.session_state.logged_in = True
        st.session_state.username = saved_user
    else:
        st.session_state.logged_in = False
        st.session_state.username = None

if "edit_index" not in st.session_state:
    st.session_state.edit_index = None

# --- ЭКРАН ВХОДА / РЕГИСТРАЦИИ ---
if not st.session_state.logged_in:
    st.title("🔐 Игровая статистика")
    tab1, tab2 = st.tabs(["Войти", "Регистрация"])
    
    with tab1:
        login_username = st.text_input("Логин")
        login_password = st.text_input("Пароль", type="password")
        remember_me = st.checkbox("Запомнить меня на 30 дней", value=True)

        if st.button("Войти"):
            if login_username in users and users[login_username] == login_password:
                st.session_state.logged_in = True
                st.session_state.username = login_username

                if remember_me:
                    # Сохраняем в cookies на 30 дней
                    controller.set("poker_user", login_username, max_age=30*24*60*60)
    
                st.rerun()
            else:
                st.error("Неверный логин или пароль")
    
    with tab2:
        new_username = st.text_input("Придумайте логин")
        new_password = st.text_input("Придумайте пароль", type="password")
        
        if st.button("Зарегистрироваться"):
            if new_username in users:
                st.error("Такой логин уже существует")
            elif len(new_username) < 3 or len(new_password) < 3:
                st.error("Логин и пароль должны быть не короче 3 символов")
            else:
                users[new_username] = new_password
                save_users()
                st.success("Регистрация успешна! Теперь войдите.")
                st.rerun()

# --- ОСНОВНОЕ ПРИЛОЖЕНИЕ ---
else:
    current_user = st.session_state.username
    st.title(f"💰 Привет, {current_user}!")
    
    if st.sidebar.button("🚪 Выйти"):
        
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.edit_index = None
        controller.remove("poker_user")  # Удаляем cookies
        st.rerun()
    
    # --- БОКОВАЯ ПАНЕЛЬ: ДОБАВЛЕНИЕ СОБЫЛИЯ ---
    disciplines = ["Холдем", "Омаха", "Турнир", "Ананас", "101", "Настолки"]

    # === УПРАВЛЕНИЕ МЕСТАМИ ===
    st.sidebar.markdown("---")
    st.sidebar.subheader("📍 Управление местами")
    
    if places:
        place_to_delete = st.sidebar.selectbox("Выберите место для удаления", ["— Не удалять —"] + places)
        if st.sidebar.button("🗑️ Удалить выбранное место"):
            if place_to_delete != "— Не удалять —":
                places.remove(place_to_delete)
                save_places()
                st.sidebar.success(f"Место '{place_to_delete}' удалено!")
                st.rerun()
    else:
        st.sidebar.info("Список мест пуст. Добавьте первое место ниже.")
    
    new_place = st.sidebar.text_input("Добавить новое место")
    if st.sidebar.button("➕ Добавить место"):
        if new_place and new_place not in places:
            places.append(new_place)
            save_places()
            st.sidebar.success(f"Место '{new_place}' добавлено!")
            st.rerun()
        elif new_place in places:
            st.sidebar.warning("Такое место уже есть в списке")
    
    # === ГЛАВНЫЙ ПЕРЕКЛЮЧАТЕЛЬ: РЕДАКТИРОВАНИЕ или ДОБАВЛЕНИЕ ===
    if st.session_state.edit_index is not None:
        # 1. РЕЖИМ РЕДАКТИРОВАНИЯ (срабатывает, если мы нажали на ✏️)
        st.sidebar.header("✏️ Редактирование сессии")

        # Берем данные записи, которую редактируем
        orig_session = all_sessions[st.session_state.edit_index]
        disc_idx = disciplines.index(orig_session['дисциплина']) if orig_session['дисциплина'] in disciplines else 0
        place_idx = places.index(orig_session['место']) if orig_session['место'] in places and places else 0 
        orig_date_obj = parse_date(orig_session['дата'])   
       
        with st.sidebar.form("edit_session_form"):
            edit_disc = st.selectbox("Дисциплина", disciplines, index=disc_idx, key=f"edit_disc_{st.session_state.edit_index}")
            edit_res = st.number_input("Результат (руб.)", value=int(orig_session['результат']), step=100, key=f"edit_res_{st.session_state.edit_index}")
            
            if places:
                edit_place = st.selectbox("Место игры", places, index=place_idx, key=f"edit_place_{st.session_state.edit_index}")
            else:
                edit_place = orig_session.get('место', '')
                
            edit_notes = st.text_area("Заметки", value=orig_session.get('заметки', ''), key=f"edit_notes_{st.session_state.edit_index}")
            edit_date = st.date_input("Дата", value=orig_date_obj, key=f"edit_date_{st.session_state.edit_index}")
            
            col1, col2 = st.columns(2)
            with col1:
                update_btn = st.form_submit_button("💾 Обновить")
            with col2:
                cancel_btn = st.form_submit_button("❌ Отмена")

            if update_btn:    
                all_sessions[st.session_state.edit_index] = {
                    "user": current_user,
                    "дисциплина": edit_disc,
                    "результат": edit_res,
                    "место": edit_place,
                    "заметки": edit_notes,
                    "дата": edit_date.strftime("%d.%m.%Y")
                }
                save_sessions()
                st.session_state.edit_index = None
                st.sidebar.success("✅ Запись обновлена!")
                st.rerun()
                            
            if cancel_btn:
                st.session_state.edit_index = None
                st.rerun()
             
    else:
        # 2. РЕЖИМ ДОБАВЛЕНИЯ (срабатывает по умолчанию, когда тумблер выключен)
        st.sidebar.header("➕ Добавить сессию")
        with st.sidebar.form("add_session_form"):
            selected_disc = st.selectbox("Дисциплина", disciplines, key="add_disc")
            res = st.number_input("Результат (руб.)", step=100, help="Отрицательное число = минус")
            if places:
                selected_place = st.selectbox("Место игры", places, key="add_place")
            else:
                st.warning("Сначала добавьте хотя бы одно место в боковой панели слева!")
                selected_place = ""
            notes = st.text_area("Заметки (необязательно)", "", key="add_notes")
            submitted = st.form_submit_button("Сохранить")
            
            if submitted:
                # 1. ДОБАВИЛИ ПРОВЕРКУ: выводим в терминал VS Code, что именно мы пытаемся сохранить
                print(f"🔍 ОТЛАДКА: Место = '{selected_place}', Результат = {res}")
                
                # 2. Проверяем, не пустое ли место
                if selected_place:
                    new_session = {
                        "user": current_user,
                        "дисциплина": selected_disc,
                        "результат": res,
                        "место": selected_place,
                        "заметки": notes,
                        "дата": datetime.now().strftime("%d.%m.%Y")
                    }

                    all_sessions.append(new_session)
                    save_sessions()
                    st.sidebar.success("✅ Сессия добавлена!")
                    st.rerun()
                else:
                    # 3. Более заметная ошибка, если место не выбрано
                    st.sidebar.error("⚠️ Ошибка: Поле 'Место' пустое!")
    
    # --- ВЫБОР ПЕРИОДА И АНАЛИТИКА ---
    st.header("📊 Аналитика")

    col1, col2 = st.columns(2)
    with col1:
        period = st.radio(
            "Показать за период:",
            ["Сегодня", "Неделя", "Месяц", "Год", "Свой период", "Всё время"],
            horizontal=True
        )
    
    with col2:
        disc_filter = st.multiselect("Дисциплина:", disciplines, default=disciplines)
    
    # Определяем границы периода
    today = datetime.now().date()
    
    if period == "Сегодня":
        start_date = today
        end_date = today
    elif period == "Неделя":
        start_date = today - timedelta(days=6)
        end_date = today
    elif period == "Месяц":
        start_date = today - timedelta(days=29)
        end_date = today
    elif period == "Год":
        start_date = today - timedelta(days=364)
        end_date = today
    elif period == "Свой период":
        col3, col4 = st.columns(2)
        with col3:
            custom_start = st.date_input("С даты:", value=today - timedelta(days=30))
        with col4:
            custom_end = st.date_input("По дату:", value=today)
        start_date, end_date = custom_start, custom_end
    else:  # "Всё время"
        start_date = None
        end_date = None
    
     # ФИЛЬТРАЦИЯ: собираем расходы пользователя за выбранный период + запоминаем их оригинальный индекс
    filtered_with_idx = []
    for i, sess in enumerate(all_sessions):
        if sess.get("user") == current_user:
            if sess['дисциплина'] in disc_filter:
                if start_date is None or (start_date <= parse_date(sess['дата']).date() <= end_date):
                    filtered_with_idx.append((i, sess))
    
     # --- АНАЛИТИКА ПО КАТЕГОРИЯМ ---
    # Берем только сами расходы (без индексов) для подсчета
    filtered_sessions = [sess for idx, sess in filtered_with_idx]
    
    if not filtered_sessions:
        st.info("За выбранный период нет игр.")
    else:
        # Аналитика по дисциплинам
        disc_totals = {}
        for sess in filtered_sessions:
            disc = sess['дисциплина']
            res = sess['результат']
            disc_totals[disc] = disc_totals.get(disc, 0) + res
        
        cols = st.columns(len(disc_totals))
        total_all = 0
        for i, (disc, res) in enumerate(disc_totals.items()):
            cols[i].metric(label=disc, value=f"{res} ₽")
            total_all += res
        
        st.divider()
                
        # Подпись периода
        if period == "Всё время":
            period_label = "за всё время"
        elif period == "Свой период":
            period_label = f"с {start_date.strftime('%d.%m.%Y')} по {end_date.strftime('%d.%m.%Y')}"
        else:
            period_label = f"за период «{period}»"

        st.subheader(f"💵 Итого {period_label}: **{total_all} ₽**")
        if total_all >= 0:
            st.success(f"💰 Итого {period_label}: **{total_all} ₽** ✅")
        else:
            st.error(f"💰 Итого {period_label}: **{total_all} ₽** ❌")
       
         # --- ИСТОРИЯ С КНОПКАМИ РЕДАКТИРОВАНИЯ И УДАЛЕНИЯ ---
        st.subheader("📜 История сессий")
        
        # Проходим в обратном порядке (новые сверху)
        for orig_idx, sess in reversed(filtered_with_idx):
            # Создаем 5 колонок для красивой строки
            row_cols = st.columns([2, 2, 2,2, 2.2, 3, 1, 1])
            
            row_cols[0].write(f"📅 {sess['дата']}")
            row_cols[1].write(f" {sess['дисциплина']}")

            result_color = "🟢" if sess['результат'] >= 0 else "🔴"
            row_cols[2].write(f"{result_color} {sess['результат']} ₽")

            row_cols[3].write(f"📍 {sess['место']}")
            row_cols[4].write(f"📝 {sess.get('заметки', '-')[:30]}...")
            
            # Кнопка Редактировать
            if row_cols[5].button("✏️", key=f"edit_{orig_idx}", help="Редактировать"):
                st.session_state.edit_index = orig_idx
                st.rerun()
            
            # Кнопка удаления. Используем orig_idx как уникальный ключ (key)
            if row_cols[6].button("🗑️", key=f"del_{orig_idx}", help="Удалить эту запись"):
                # Удаляем запись из общего списка по её оригинальному индексу
                all_sessions.pop(orig_idx)
                save_sessions()
                st.session_state.edit_index = None # Сбрасываем редактирование, если удалили
                st.success("Запись удалена!")
                st.rerun() # Перезапускаем приложение, чтобы обновить экран