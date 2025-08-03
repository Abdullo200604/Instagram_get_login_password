import json
import os

# Fayl va papka nomlari
DATA_DIR = "data"
DATA_FILE = os.path.join(DATA_DIR, "users.json")

# Papkani yaratish (agar yo'q bo'lsa)
os.makedirs(DATA_DIR, exist_ok=True)

# Fayl mavjud bo'lmasa, bo'sh list bilan yaratamiz
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)

def load_users():
    """Foydalanuvchilar ro'yxatini JSON fayldan yuklash"""
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    """Foydalanuvchilar ro'yxatini JSON faylga saqlash"""
    with open(DATA_FILE, "w") as f:
        json.dump(users, f, indent=4)

def add_user(user_id, full_name, gmail):
    """Yangi foydalanuvchini qo‘shish. Avval mavjudligini tekshiradi"""
    users = load_users()
    for user in users:
        if user["user_id"] == user_id:
            return False  # allaqachon mavjud

    users.append({
        "user_id": user_id,
        "full_name": full_name,
        "gmail": gmail
    })
    save_users(users)
    return True

def get_user(user_id):
    """ID orqali foydalanuvchini topish"""
    users = load_users()
    for user in users:
        if user["user_id"] == user_id:
            return user
    return None
