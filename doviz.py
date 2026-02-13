# src/doviz.py
import requests
import xml.etree.ElementTree as ET

def doviz_getir():
    """
    TCMB sitesinden güncel Dolar ve Euro kurunu çeker.
    Web Scraping (Veri Kazıma) tekniği kullanılır.
    """
    url = "https://www.tcmb.gov.tr/kurlar/today.xml"
    
    print("⏳ TCMB sitesine bağlanılıyor...")
    
    try:
        # 1. Siteye İstek At (Bağlan)
        cevap = requests.get(url)
        
        # Eğer site '200 OK' dediyse (Bağlantı başarılıysa)
        if cevap.status_code == 200:
            # 2. Gelen veriyi parçala
            kok = ET.fromstring(cevap.content)
            
            # XML içinden Dolar'ı bul (Currency Code="USD")
            dolar_satis = kok.find("./Currency[@Kod='USD']/BanknoteSelling").text
            
            # XML içinden Euro'yu bul (Currency Code="EUR")
            euro_satis = kok.find("./Currency[@Kod='EUR']/BanknoteSelling").text
            
            return {
                "DOLAR": float(dolar_satis), 
                "EURO": float(euro_satis)
            }
        else:
            return None # Siteye ulaşılamadı
            
    except Exception as hata:
        print(f"❌ Bağlantı hatası: {hata}")
        return None

# Test için (Bu dosyayı direkt çalıştırırsan burası çalışır)
if __name__ == "__main__":
    kurlar = doviz_getir()
    print(kurlar)