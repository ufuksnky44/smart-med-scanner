import google.generativeai as genai

print("Yapay Zeka (Gemini) Baglantisi Kuruluyor...")

# Buraya kendi API anahtarını yapıştırmayı unutma
genai.configure(api_key="AIzaSyCWbDfpqOZdyOzKk1MNuaLXbzG7VqaPq94")

# Hata mesajında açıkça istenilen en güncel modeli doğrudan tanımlıyoruz
model = genai.GenerativeModel('gemini-3.8-flash')

def generate_medicine_summary(medicine_name: str, ocr_text: str = "") -> str:
    prompt = f"""
    Sen uzman bir eczacı asistanısın. Aşağıdaki ilaç ismi veya OCR ile okunmuş kutu metni üzerinden şu 3 bilgiyi detaylıca ve akıcı bir Türkçe ile sağla:
    
    1. İlacın Amacı: Bu ilaç nedir ve genel olarak ne için kullanılır?
    2. Muadilleri: Bu ilaçla aynı etkilere sahip piyasadaki benzer/muadil ilaçlar nelerdir?
    3. Temel Farklar: Okunan bu ilacın, saydığın muadillerinden ayrılan temel özellikleri (etken madde yoğunluğu, yan etkileri, kullanım şekli vb.) nelerdir?

    İlaç/Metin: {medicine_name} {ocr_text}
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"AI Hatasi: {e}")
        return "Yapay zeka analizi sirasinda bir hata olustu. Hata terminalde yaziyor."