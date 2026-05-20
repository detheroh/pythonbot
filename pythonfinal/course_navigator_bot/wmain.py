import telebot
from telebot import types
import wconfig as wconfig
import database.wdb_manager as db

bot = telebot.TeleBot(wconfig.TOKEN)

# Инициализируем БД при запуске
db.init_db()

# Временное хранилище для состояний теста (чтобы не усложнять FSM)
user_test_states = {}

def get_main_menu():
    """Создает главное меню бота (Пользовательский интерфейс)."""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_catalog = types.KeyboardButton("🗂️ Каталог направлений")
    btn_test = types.KeyboardButton("🧠 Пройти тест на интересы")
    btn_fav = types.KeyboardButton("⭐ Моё Избранное")
    btn_help = types.KeyboardButton("❓ Помощь / Команды")
    markup.add(btn_catalog, btn_test)
    markup.add(btn_fav, btn_help)
    return markup

# ================= КОМАНДЫ И ОСНОВНЫЕ СЦЕНАРИИ =================

@bot.message_handler(commands=['start'])
def send_welcome(message):
    db.register_user(message.from_user.id, message.from_user.username, message.from_user.first_name)
    db.log_message(message.from_user.id, "user", message.text)
    
    welcome_text = (
        f"Привет, {message.from_user.first_name}! 👋\n"
        "Я бот-навигатор по онлайн-курсам. Помогу тебе определиться с будущей профессией "
        "и подберу лучшие образовательные ресурсы по твоим интересам.\n\n"
        "Используй меню ниже или команду /help для просмотра всех возможностей!"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_menu())
    db.log_message(message.from_user.id, "bot", welcome_text)

@bot.message_handler(commands=['help'])
@bot.message_handler(func=lambda msg: msg.text == "❓ Помощь / Команды")
def send_help(message):
    db.log_message(message.from_user.id, "user", message.text)
    help_text = (
        "📚 **Список доступных команд и возможностей:**\n"
        "1. /start — Перезапустить бота и открыть главное меню\n"
        "2. /help — Показать это справочное сообщение\n"
        "3. /catalog — Просмотр всех курсов по категориям\n"
        "4. /test — Интерактивный тест для определения направления\n"
        "5. /favorites — Посмотреть сохраненные курсы\n"
        "6. /clear — Очистить ваш список избранного\n\n"
        "Вы также можете использовать удобные кнопки на клавиатуре!"
    )
    bot.send_message(message.chat.id, help_text, parse_mode="Markdown")
    db.log_message(message.from_user.id, "bot", help_text)

# ================= КАТАЛОГ КУРСОВ (КНОПКИ) =================

@bot.message_handler(commands=['catalog'])
@bot.message_handler(func=lambda msg: msg.text == "🗂️ Каталог направлений")
def show_catalog(message):
    db.log_message(message.from_user.id, "user", message.text)
    markup = types.InlineKeyboardMarkup(row_width=1)
    
    for category in wconfig.COURSES_DATA.keys():
        markup.add(types.InlineKeyboardButton(text=category, callback_data=f"cat_{category}"))
        
    text = "Выберите сферу деятельности, которая вам наиболее интересна:"
    bot.send_message(message.chat.id, text, reply_markup=markup)
    db.log_message(message.from_user.id, "bot", text)

# ================= ИНТЕРАКТИВНЫЙ ТЕСТ (ДИАЛОГ И ЛОГИКА) =================

@bot.message_handler(commands=['test'])
@bot.message_handler(func=lambda msg: msg.text == "🧠 Пройти тест на интересы")
def start_test(message):
    db.log_message(message.from_user.id, "user", message.text)
    user_id = message.from_user.id
    user_test_states[user_id] = {"programming": 0, "design": 0, "marketing": 0, "step": 1}
    
    q_text = "Вопрос 1 из 3: Что вам ближе всего по душе?"
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("Решать логические задачи, писать алгоритмы", callback_data="q1_prog"),
        types.InlineKeyboardButton("Рисовать, подбирать цвета, создавать визуал", callback_data="q1_design"),
        types.InlineKeyboardButton("Общаться с людьми, продвигать идеи, продавать", callback_data="q1_market")
    )
    bot.send_message(message.chat.id, q_text, reply_markup=markup)
    db.log_message(user_id, "bot", q_text)

# ================= ИЗБРАННОЕ =================

@bot.message_handler(commands=['favorites'])
@bot.message_handler(func=lambda msg: msg.text == "⭐ Моё Избранное")
def show_favorites(message):
    db.log_message(message.from_user.id, "user", message.text)
    user_id = message.from_user.id
    favs = db.get_favorites(user_id)
    
    if not favs:
        res = "Ваш список избранных курсов пока пуст. Вы можете добавить курсы через каталог!"
    else:
        res = "⭐ **Ваши сохраненные курсы и направления:**\n\n" + "\n".join([f"• {f}" for f in favs])
        res += "\n\nЧтобы очистить список, введите /clear"
        
    bot.send_message(message.chat.id, res, parse_mode="Markdown")
    db.log_message(user_id, "bot", res)

@bot.message_handler(commands=['clear'])
def clear_favs_command(message):
    db.log_message(message.from_user.id, "user", message.text)
    db.clear_favorites(message.from_user.id)
    text = "🗑️ Ваш список избранного успешно очищен!"
    bot.send_message(message.chat.id, text)
    db.log_message(message.from_user.id, "bot", text)

# ================= ОБРАБОТКА CALLBACK ЗАПРОСОВ (КЛИКИ КНОПОК) =================

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    user_id = call.from_user.id
    data = call.data
    
    # Сценарий каталога
    if data.startswith("cat_"):
        category = data.split("_")[1]
        markup = types.InlineKeyboardMarkup(row_width=1)
        for course in wconfig.COURSES_DATA[category].keys():
            markup.add(types.InlineKeyboardButton(text=course, callback_data=f"course_{course}"))
        markup.add(types.InlineKeyboardButton(text="⬅️ Назад к категориям", callback_data="back_to_cats"))
        
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, 
                              text=f"📚 Курсы по направлению *{category}*:", reply_markup=markup, parse_mode="Markdown")
        
    elif data == "back_to_cats":
        markup = types.InlineKeyboardMarkup(row_width=1)
        for category in wconfig.COURSES_DATA.keys():
            markup.add(types.InlineKeyboardButton(text=category, callback_data=f"cat_{category}"))
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, 
                              text="Выберите сферу деятельности:", reply_markup=markup)
        
    elif data.startswith("course_"):
        course_name = data.replace("course_", "")
        
        # Поиск курса и его ссылки в нашем новом словаре config.py
        course_info = None
        for cat, courses in wconfig.COURSES_DATA.items():
            if course_name in courses:
                course_info = courses[course_name]
                break
        
        if course_info:
            response_text = (
        f"📖 **Направление:** {course_name}\n\n"
        f"🎯 **Рекомендуемый курс:** {course_info}\n\n"
        f"_Выберите действие ниже:_"
         )
        else:
            response_text = "⚠️ Извините, информация о курсе не найдена."
        
        # Создаем кнопки действий
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(text="⭐ Добавить в избранное", callback_data=f"addfav_{course_name}"))
        markup.add(types.InlineKeyboardButton(text="⬅️ Назад к категориям", callback_data="back_to_cats"))
        
        # ВАЖНО: Должен быть включен parse_mode="Markdown", чтобы ссылка стала кликабельной
        bot.send_message(call.message.chat.id, response_text, reply_markup=markup, parse_mode="Markdown", disable_web_page_preview=False)                           
        
    elif data.startswith("addfav_"):
        course_to_add = data.replace("addfav_", "")
        success = db.add_to_favorites(user_id, course_to_add)
        msg_text = f"✅ Курс «{course_to_add}» добавлен в ваше избранное!" if success else "⚠️ Этот курс уже есть в вашем избранном!"
        bot.answer_callback_query(call.id, text=msg_text, show_alert=True)

    # Сценарии Теста
    elif data.startswith("q1_") or data.startswith("q2_"):
        if user_id not in user_test_states:
            bot.send_message(call.message.chat.id, "Извините, сессия теста истекла. Начните заново с помощью /test.")
            return
            
        # Начисление баллов по первому вопросу
        if "prog" in data: user_test_states[user_id]["programming"] += 1
        elif "design" in data: user_test_states[user_id]["design"] += 1
        elif "market" in data: user_test_states[user_id]["marketing"] += 1
        
        # Переход к Вопросу 2
        if data.startswith("q1_"):
            q_text = "Вопрос 2 из 3: Какой инструмент или рабочая среда вам кажется интереснее?"
            markup = types.InlineKeyboardMarkup(row_width=1)
            markup.add(
                types.InlineKeyboardButton("Редактор кода (VS Code, PyCharm)", callback_data="q2_prog"),
                types.InlineKeyboardButton("Графический редактор (Photoshop, Figma)", callback_data="q2_design"),
                types.InlineKeyboardButton("Панель аналитики, социальные сети", callback_data="q2_market")
            )
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=q_text, reply_markup=markup)
        # Переход к Вопросу 3
        elif data.startswith("q2_"):
            q_text = "Вопрос 3 из 3: Результат чьей работы вызывает у вас наибольшее восхищение?"
            markup = types.InlineKeyboardMarkup(row_width=1)
            markup.add(
                types.InlineKeyboardButton("Сложное, быстро работающее приложение/сайт", callback_data="q3_prog"),
                types.InlineKeyboardButton("Красивый, стильный постер или интерфейс игры", callback_data="q3_design"),
                types.InlineKeyboardButton("Вирусный рекламный ролик или успешный бренд", callback_data="q3_market")
            )
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=q_text, reply_markup=markup)

    elif data.startswith("q3_"):
        if user_id not in user_test_states: return
        if "prog" in data: user_test_states[user_id]["programming"] += 1
        elif "design" in data: user_test_states[user_id]["design"] += 1
        elif "market" in data: user_test_states[user_id]["marketing"] += 1
        
        # Считаем результаты теста (алгоритм обработки)
        scores = user_test_states[user_id]
        results = [("Программирование", scores["programming"]), ("Дизайн", scores["design"]), ("Маркетинг", scores["marketing"])]
        # Сортируем по убыванию баллов
        recommended = max(results, key=lambda item: item[1])[0]
        
        res_text = (
            f"🏁 **Тест завершен!**\n\n"
            f"Анализ ваших ответов показывает, что вам больше всего подходит сфера: **{recommended}**! 🎯\n\n"
            f"Рекомендуем открыть главное меню, выбрать кнопку *🗂️ Каталог направлений* и изучить курсы в секции «{recommended}»."
        )
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=res_text, parse_mode="Markdown")
        db.log_message(user_id, "bot", res_text)
        # Удаляем стейт
        user_test_states.pop(user_id, None)

# ================= ОБРАБОТКА ОШИБОК И НЕИЗВЕСТНОГО ВВОДА =================

@bot.message_handler(func=lambda message: True)
def handle_unknown_messages(message):
    """Корректная реакция на любой непредусмотренный текст или пустой ввод."""
    db.log_message(message.from_user.id, "user", message.text)
    
    # Защита от пустого ввода или пробелов
    if not message.text or message.text.strip() == "":
        err_text = "⚠️ Извините, ваше сообщение кажется пустым. Пожалуйста, отправьте текст или воспользуйтесь кнопками меню."
        bot.reply_to(message, err_text)
        db.log_message(message.from_user.id, "bot", err_text)
        return

    # Ответ на неизвестные текстовые команды
    error_response = (
        "🤔 Я вас не совсем понял. Я умею работать только по командам из меню.\n\n"
        "Пожалуйста, воспользуйтесь интерактивными кнопками на клавиатуре ниже или введите /help, "
        "чтобы узнать, как правильно со мной общаться."
    )
    bot.send_message(message.chat.id, error_response, reply_markup=get_main_menu())
    db.log_message(message.from_user.id, "bot", error_response)

if __name__ == '__main__':
    print("Бот запущен и готов к работе...")
    try:
        bot.infinity_polling()
    except Exception as e:
        print(f"Ошибка падения подключения: {e}")