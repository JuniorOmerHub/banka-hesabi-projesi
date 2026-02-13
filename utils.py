# src/utils.py
import re # <--- Regex Modülü

def islem_takibi(func):
    def wrapper(*args, **kwargs):
        print(f"🔔 İşlem Başlıyor: {func.__name__}")
        sonuc = func(*args, **kwargs)
        print(f"🔕 İşlem Bitti: {func.__name__}")
        return sonuc
    return wrapper

def email_kontrol(email):
    # Regex ile e-posta formatı kontrolü
    kalip = r"^[\w\.-]+@[\w\.-]+\.[a-zA-Z]+$"
    if re.search(kalip, email):
        return True
    return False