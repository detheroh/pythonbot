# 🤖 Course Navigator Bot

A Telegram chatbot that helps users find their professional direction and discover online courses based on their interests.

---

## 📌 Project Description

Course Navigator Bot is a Telegram-based chatbot built with Python. It allows users to browse a catalog of online courses across three professional tracks — Programming, Design, and Marketing — take an interactive interest test to find the best-fitting direction, and save favorite courses for later.

---

## 🛠 Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| pyTelegramBotAPI 4.26.0 | Telegram Bot API integration |
| SQLite3 | Local database for storing user data |
| Telegram Bot API | Chat interface and user interaction |

---

## ⚙️ Installation

1. **Clone the repository or download the project files**

2. **Make sure Python 3 is installed**
   ```
   python --version
   ```

3. **Install the required dependencies**
   ```
   pip install -r requirements.txt
   ```

4. **Set your bot token** in `wconfig.py`:
   ```python
   TOKEN = "your_telegram_bot_token_here"
   ```
   To get a token, message [@BotFather](https://t.me/BotFather) on Telegram and create a new bot.

---

## 🚀 How to Run

1. Open a terminal and navigate to the project folder:
   ```
   cd course_navigator_bot
   ```

2. Run the bot:
   ```
   py wmain.py
   ```

3. Open Telegram, find your bot and press **Start** or type `/start`.

---

## 💬 Bot Commands

| Command | Description |
|---|---|
| `/start` | Start the bot and open the main menu |
| `/help` | Show all available commands |
| `/catalog` | Browse courses by category |
| `/test` | Take the interest test |
| `/favorites` | View your saved courses |
| `/clear` | Clear your favorites list |

---

## 📋 Usage Examples

**Browsing the catalog:**
> User presses 🗂️ Catalog → selects "Programming" → selects "Python Developer" → gets a course recommendation with a link → can add it to favorites

**Taking the interest test:**
> User presses 🧠 Take the test → answers 3 questions → bot calculates scores and recommends the best-fitting professional direction

**Managing favorites:**
> User adds courses from the catalog → presses ⭐ My Favorites → sees the saved list → can clear it with /clear

---

## 🗄 Project Structure

```
course_navigator_bot/
│
├── wmain.py           # Main file — bot logic and message handlers
├── wconfig.py         # Bot token and courses data
├── requirements.txt   # Project dependencies
├── README.md          # Project documentation
│
└── database/
    ├── __init__.py
    └── wdb_manager.py # Database operations (SQLite)
```

---

## 🗃 Database Schema

The bot uses SQLite3 with three tables:

- **users** — stores registered users (id, username, first name, registration date)
- **favorites** — stores each user's saved courses
- **message_history** — logs all messages between the user and the bot

---

## 📸 Screenshots

![alt text](image-1.png)