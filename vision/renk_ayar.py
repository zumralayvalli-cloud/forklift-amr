import json
import os

import cv2
import numpy as np

# Ek Teknik Şartname Şekil 5-6: çizgi ortası TURUNCU, iki yanı MAVİ.
# Renk değerleri ışığa ve kameraya göre değiştiği için ayarları bu araçla ölçüp
# renk_ayar.json dosyasına kaydediyoruz. Çizgi takibi bu dosyayı okuyacak.

AYAR_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renk_ayar.json")

VARSAYILAN = {
    "turuncu": {"alt": [5, 170, 140], "ust": [22, 255, 255]},
    "mavi": {"alt": [95, 80, 50], "ust": [130, 255, 255]},
}
# Tıklanan noktanın etrafındaki pay (H, S, V) ve tıklamadan sonra uygulanan alt sınırlar.
# Turuncunun doygunluk alt sınırı yüksek tutulur, yoksa cilt ve sıcak ışıklı yüzeyler de turuncu sayılır.
TOLERANS = (8, 50, 50)
MIN_S = {"turuncu": 150, "mavi": 70}
MIN_V = {"turuncu": 110, "mavi": 40}
YOKSAY_KARE = 8   # kaydırıcılar programla ayarlanınca sonraki kareler okunmaz (eski değeri geri yazmasın)
KERNEL = np.ones((5, 5), np.uint8)


def yukle():
    if os.path.exists(AYAR_DOSYASI):
        with open(AYAR_DOSYASI, encoding="utf-8") as f:
            return json.load(f)
    return json.loads(json.dumps(VARSAYILAN))


def maske_uret(hsv, ayar_renk):
    maske = cv2.inRange(hsv, np.array(ayar_renk["alt"]), np.array(ayar_renk["ust"]))
    return cv2.morphologyEx(maske, cv2.MORPH_OPEN, KERNEL)


def main():
    ayar = yukle()
    durum = {"secili": "turuncu", "hsv": None, "tik": None, "tik_hsv": None, "yoksay": 0, "fare": None}
    ad_alt = ("H alt", "S alt", "V alt")
    ad_ust = ("H ust", "S ust", "V ust")

    cv2.namedWindow("Kamera")
    cv2.namedWindow("Ayar", cv2.WINDOW_NORMAL)
    for ad, limit in zip(ad_alt + ad_ust, (179, 255, 255, 179, 255, 255)):
        cv2.createTrackbar(ad, "Ayar", 0, limit, lambda v: None)

    def trackbar_yaz():
        a = ayar[durum["secili"]]
        for ad, v in zip(ad_alt, a["alt"]):
            cv2.setTrackbarPos(ad, "Ayar", int(v))
        for ad, v in zip(ad_ust, a["ust"]):
            cv2.setTrackbarPos(ad, "Ayar", int(v))
        durum["yoksay"] = YOKSAY_KARE

    def trackbar_oku():
        ayar[durum["secili"]]["alt"] = [cv2.getTrackbarPos(a, "Ayar") for a in ad_alt]
        ayar[durum["secili"]]["ust"] = [cv2.getTrackbarPos(a, "Ayar") for a in ad_ust]

    def renk_sec(ad):
        durum["secili"] = ad
        trackbar_yaz()
        print("Secili renk:", ad.upper(), ayar[ad])

    def tikla(olay, x, y, flags, param):
        durum["fare"] = (x, y)
        if olay != cv2.EVENT_LBUTTONDOWN or durum["hsv"] is None:
            return
        yama = durum["hsv"][max(0, y - 3):y + 4, max(0, x - 3):x + 4].reshape(-1, 3)
        h, s, v = (int(np.median(yama[:, i])) for i in range(3))
        ad = durum["secili"]
        durum["tik"], durum["tik_hsv"] = (x, y), (h, s, v)
        ayar[ad]["alt"] = [max(0, h - TOLERANS[0]), max(MIN_S[ad], s - TOLERANS[1]), max(MIN_V[ad], v - TOLERANS[2])]
        ayar[ad]["ust"] = [min(179, h + TOLERANS[0]), 255, 255]
        trackbar_yaz()
        print(f"Tiklanan nokta HSV = ({h}, {s}, {v})  ->  {ad} araligi: {ayar[ad]}")

    cv2.setMouseCallback("Kamera", tikla)
    trackbar_yaz()

    cap = cv2.VideoCapture(0)
    print("Tuslar (Kamera penceresi secili olmali): o = turuncu, b = mavi, r = secili rengi sifirla, s = kaydet, q = cik")
    print("Fareyi seridin uzerinde gezdirin: ekranda altindaki HSV degeri gorunur. Sonra tiklayin.")
    print("Kamera onunde sadece seritler olsun: yuz, el ve sicak isikli yuzeyler turuncu gibi gorunebilir.")
    print("Beklenen: turuncu H 8-20 S>170 V>150, mavi H 100-125 S>120 V>80")

    while True:
        ok, kare = cap.read()
        if not ok:
            print("Kamera okunamadi")
            break
        if durum["yoksay"] > 0:
            durum["yoksay"] -= 1
        else:
            trackbar_oku()
        durum["hsv"] = cv2.cvtColor(kare, cv2.COLOR_BGR2HSV)

        onizleme = np.zeros_like(kare)
        onizleme[maske_uret(durum["hsv"], ayar["mavi"]) > 0] = (255, 100, 0)
        onizleme[maske_uret(durum["hsv"], ayar["turuncu"]) > 0] = (0, 140, 255)

        a = ayar[durum["secili"]]
        if durum["fare"]:
            fx, fy = durum["fare"]
            if 0 <= fy < kare.shape[0] and 0 <= fx < kare.shape[1]:
                fh, fs, fv = (int(c) for c in durum["hsv"][fy, fx])
                cv2.drawMarker(kare, (fx, fy), (255, 0, 255), cv2.MARKER_CROSS, 14, 1)
                cv2.putText(kare, f"Fare HSV ({fh}, {fs}, {fv})", (10, 108),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2)
        if durum["tik"]:
            cv2.drawMarker(kare, durum["tik"], (0, 255, 0), cv2.MARKER_CROSS, 20, 2)
            cv2.putText(kare, f"Tik HSV {durum['tik_hsv']}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(kare, f"SECILI: {durum['secili'].upper()}   o/b: renk  r: sifirla  s: kaydet  q: cik",
                    (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
        cv2.putText(kare, f"alt {a['alt']}  ust {a['ust']}", (10, 52), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2)

        cv2.imshow("Kamera", kare)
        cv2.imshow("Maske (turuncu=turuncu, mavi=mavi)", onizleme)

        tus = cv2.waitKey(1) & 0xFF
        if 65 <= tus <= 90:
            tus += 32  # büyük harf de çalışsın
        if tus == ord("q"):
            break
        elif tus == ord("o"):
            renk_sec("turuncu")
        elif tus == ord("b"):
            renk_sec("mavi")
        elif tus == ord("r"):
            ayar[durum["secili"]] = json.loads(json.dumps(VARSAYILAN[durum["secili"]]))
            trackbar_yaz()
            print(durum["secili"].upper(), "varsayilana sifirlandi:", ayar[durum["secili"]])
        elif tus == ord("s"):
            with open(AYAR_DOSYASI, "w", encoding="utf-8") as f:
                json.dump(ayar, f, indent=2)
            print("Kaydedildi:", AYAR_DOSYASI)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()