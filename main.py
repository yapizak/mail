from llama_cpp import Llama
import feedparser
from fastapi import FastAPI,HTTPException
import json
import os 

app=FastAPI()


llm = Llama(
    model_path="models/Meta-Llama-3-8B-Instruct-Q4_K_M.gguf", 
    n_gpu_layers=-1, 
    n_ctx=2048,      #mesaj uzunlugu
    verbose=True    
)
system_prompt = """Sen profesyonel bir metin yazarısın. Görevin, sana verilen ÖRNEK MAİL formatını ve tonunu TAKLİT EDEREK yeni bir mail yazmaktır.
    
    KURALLAR:
    1. Sadece Türkçe yaz.
    2. Asla İngilizce açıklama ekleme.
    3. Örnekteki samimiyet ve profesyonellik dengesini koru.
    4.Kişinin ismnine göre bey/hanım olarak hitap et.
    """
def haber(sek):
    url=f"https://news.google.com/rss/search?q={sek}&hl=tr-TR&gl=TR&ceid=TR:tr"
    feed=feedparser.parse(url)
    if feed.entries:
        return feed.entries[0].title
    else:
        return f"{sek}gelismeler"
@app.get("/dosyamail")



def dosya():
    jdosya="ornek.json"
    with open (jdosya,"r",encoding="utf-8") as f:
        veri=json.load(f)
        isim=veri.get("isim")
        sektor=veri.get("sektor")
        
        sirket=veri.get("sirket")

        haberget=haber(sektor)

        ornekmailyol="mailornek.txt"
        ornekmailicerik=""
        if os.path.exists(ornekmailyol):
            with open(ornekmailyol,"r",encoding="utf-8") as om:
                ornekmailicerik=om.read()
    user_prompt = f"""
    REFERANS ALINACAK ÖRNEK MAİL (Bunun tarzını kopyala):
    
    {ornekmailicerik}
    

    YENİ MAİL İÇİN BİLGİLER:
    - Alıcı: {isim}
    - Şirket: {sirket}
    - Haber (Giriş Cümlesi): "{haberget}"
    - Gönderen: Yağız Akçalı
    -Şirket bilgisi gönderecegimiz kişinin.
    GÖREV:
    Yukarıdaki "REFERANS ÖRNEK MAİL" yapısını kullanarak, yeni bilgilerle {isim} Bey/Hanım'a mail yaz.
    """
    
    
    print("cevap üretiliyo")
    output=llm.create_chat_completion(
        messages=[{"role":"system","content":system_prompt},
                  {"role":"user","content":user_prompt}
                  ],temperature=1.0,
                  max_tokens=500
    )
    utext=output["choices"][0]["message"]["content"]
    temiz_mail = utext.replace("\n", " ") 
    return {
        "durum":"başarılı",
        "kullanılanhaber":haberget,
        "sonucmail":temiz_mail}
if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000)