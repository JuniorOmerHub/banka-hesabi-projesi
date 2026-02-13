# src/models.py
import psycopg2 
import datetime
from .utils import islem_takibi

class Banka:
    def __init__(self):
        # --- ⚙️ POSTGRESQL AYARLARI ---
        self.db_config = {
            "dbname": "postgres",
            "user": "postgres",
            "password": "1234",
            "host": "localhost",
            "port": "5432"
        }
        
        try:
            self.baglanti = psycopg2.connect(**self.db_config)
            self.imlec = self.baglanti.cursor()
            # print("🔌 Veritabanı Bağlantısı Başarılı (PostgreSQL)")
        except psycopg2.Error as e:
            # GUI should handle this exception
            raise Exception(f"Veritabanına bağlanılamadı: {e}")

        # Tabloları oluştur
        self.__tablo_olustur()
        
        # Varsayılan hesap kontrolü
        self.__hesap_kontrol()

    def __tablo_olustur(self):
        komut = """
        CREATE TABLE IF NOT EXISTS hesaplar (
            id SERIAL PRIMARY KEY,
            bakiye REAL,
            sifre TEXT
        )
        """
        self.imlec.execute(komut)
        
        komut_gecmis = """
        CREATE TABLE IF NOT EXISTS hareketler (
            id SERIAL PRIMARY KEY,
            islem_tarihi TEXT,
            aciklama TEXT
        )
        """
        self.imlec.execute(komut_gecmis)
        self.baglanti.commit()

    def __hesap_kontrol(self):
        self.imlec.execute("SELECT * FROM hesaplar")
        veri = self.imlec.fetchone()
        
        if not veri:
            self.imlec.execute("INSERT INTO hesaplar (bakiye, sifre) VALUES (%s, %s)", (1000.0, "1234"))
            self.baglanti.commit()

    # --- KULLANICI İŞLEMLERİ ---

    def giris_yap(self, girilen_sifre):
        self.imlec.execute("SELECT sifre FROM hesaplar WHERE id=1")
        sonuc = self.imlec.fetchone()
        if sonuc:
            return girilen_sifre == sonuc[0]
        return False

    def bakiye_goster(self):
        self.imlec.execute("SELECT bakiye FROM hesaplar WHERE id=1")
        return self.imlec.fetchone()[0]

    def para_yatir(self, miktar):
        try:
            yeni_bakiye = self.bakiye_goster() + miktar
            self.imlec.execute("UPDATE hesaplar SET bakiye = %s WHERE id=1", (yeni_bakiye,))
            
            zaman = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
            aciklama = f"[{zaman}] Yatırılan: {miktar} TL"
            self.imlec.execute("INSERT INTO hareketler (islem_tarihi, aciklama) VALUES (%s, %s)", (zaman, aciklama))
            
            self.baglanti.commit()
            return True, f"{miktar} TL yatırıldı.", yeni_bakiye
        except Exception as e:
            return False, f"Hata: {e}", 0

    @islem_takibi
    def para_cek(self, miktar):
        mevcut_bakiye = self.bakiye_goster()
        
        if 0 < miktar <= mevcut_bakiye:
            try:
                yeni_bakiye = mevcut_bakiye - miktar
                self.imlec.execute("UPDATE hesaplar SET bakiye = %s WHERE id=1", (yeni_bakiye,))
                
                zaman = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
                aciklama = f"[{zaman}] Çekilen: {miktar} TL"
                self.imlec.execute("INSERT INTO hareketler (islem_tarihi, aciklama) VALUES (%s, %s)", (zaman, aciklama))
                
                self.baglanti.commit()
                return True, f"Paranızı alınız.", yeni_bakiye
            except Exception as e:
                 return False, f"Hata: {e}", mevcut_bakiye
        else:
            return False, "Yetersiz bakiye veya hatalı miktar!", mevcut_bakiye

    def para_gonder(self, alici_id, miktar):
        # 1. Kendi bakiyeni kontrol et
        mevcut_bakiye = self.bakiye_goster()
        
        if miktar <= 0 or miktar > mevcut_bakiye:
            return False, "Yetersiz bakiye veya hatalı miktar!"

        # 2. Alıcı var mı diye bak
        self.imlec.execute("SELECT * FROM hesaplar WHERE id = %s", (alici_id,))
        alici = self.imlec.fetchone()
        
        if not alici:
            return False, "Alıcı hesap bulunamadı!"

        try:
            # A) Gönderenden parayı düş
            yeni_bakiye_gonderen = mevcut_bakiye - miktar
            self.imlec.execute("UPDATE hesaplar SET bakiye = %s WHERE id=1", (yeni_bakiye_gonderen,))
            
            # B) Alıcıya parayı ekle
            eski_bakiye_alici = alici[1] 
            yeni_bakiye_alici = eski_bakiye_alici + miktar
            self.imlec.execute("UPDATE hesaplar SET bakiye = %s WHERE id = %s", (yeni_bakiye_alici, alici_id))
            
            # C) Kayıtları Ekle
            zaman = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
            aciklama = f"[{zaman}] Transfer: {alici_id} nolu hesaba {miktar} TL gönderildi."
            self.imlec.execute("INSERT INTO hareketler (islem_tarihi, aciklama) VALUES (%s, %s)", (zaman, aciklama))

            self.baglanti.commit() # Onayla
            return True, f"Transfer Başarılı!"
            
        except Exception as e:
            self.baglanti.rollback() # Hata varsa geri al
            return False, f"Transfer hatası: {e}"

    def gecmisi_goster(self):
        self.imlec.execute("SELECT aciklama FROM hareketler ORDER BY id DESC")
        veriler = self.imlec.fetchall()
        # Return list of strings
        return [satir[0] for satir in veriler]

    def __del__(self):
        if hasattr(self, 'baglanti'):
            self.baglanti.close()

class EgitimHesabi(Banka):
    @islem_takibi
    def para_cek(self, miktar):
        if miktar > 500:
            return False, "Eğitim hesabında tek seferde en fazla 500 TL çekebilirsiniz!", self.bakiye_goster()
        return super().para_cek(miktar)