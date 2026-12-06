
import logging
import os
import threading
import time

import paho.mqtt.client as mqtt

from arayuz import uygulama_olustur
from gorev_yoneticisi import GorevYoneticisi
from plc_istemci import PlcIstemci
from nav2_baglanti import Nav2Baglanti


# MQTT bağlantı ayarları
BROKER = "localhost"
MQTT_PORT = 1883
ARAYUZ_PORT = int(os.environ.get("ARAYUZ_PORT", "8080"))


# Görev yöneticisi ve Nav2 bağlantısı
robot = GorevYoneticisi()
nav2 = Nav2Baglanti()
kilit = threading.Lock()

son_hedef = None


# MQTT bağlantısı
def baglandi(client, userdata, flags, reason_code, properties):
    print("Broker'a bağlandı:", reason_code)
    client.subscribe("amr/qr")
    client.subscribe("amr/kill")


# MQTT mesajlarını işleme
def mesaj_geldi(client, userdata, msg):
    metin = msg.payload.decode()

    with kilit:
        if msg.topic == "amr/qr":
            robot.qr_okundu(metin)

        elif msg.topic == "amr/kill":
            if metin == "1":
                print("!!! Kill switch basıldı")
                robot.acil_durdur()
            else:
                print("Kill switch bırakıldı")
                robot.devam_et()


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = baglandi
client.on_message = mesaj_geldi

mqtt_var = False

try:
    client.connect(BROKER, MQTT_PORT)
    client.loop_start()
    mqtt_var = True

except OSError:
    print(
        "MQTT broker bulunamadı: QR ve kill yalnızca "
        "arayüzün geliştirme panelinden girilebilir"
    )


# Web kontrol arayüzü
logging.getLogger("werkzeug").setLevel(logging.ERROR)

uygulama = uygulama_olustur(robot, kilit)

threading.Thread(
    target=lambda: uygulama.run(
        host="0.0.0.0",
        port=ARAYUZ_PORT,
        threaded=True,
        use_reloader=False
    ),
    daemon=True,
).start()

print(f"Arayüz: http://localhost:{ARAYUZ_PORT}")


# PLC bağlantısını başlat
plc = PlcIstemci(robot, kilit)
plc.start()


son_durum = None
son_zaman = time.monotonic()


# Ana çalışma döngüsü
try:
    while True:

        simdi = time.monotonic()

        # Nav2 sonucunu kontrol et
        nav2.sonuc_kontrol()

        with kilit:

            robot.adim(simdi - son_zaman)

            hedef = robot.hareket_hedefi()

            # Navigasyon hatası kontrolü
            if nav2.sonuc == "HATA":
                robot.hata_bildir("Navigasyon başarısız")
                nav2.sonuc = None
                hedef = None
                son_hedef = None

            # Navigasyon iptal sonucu
            elif nav2.sonuc == "IPTAL":
                if hedef == son_hedef and hedef is not None:
                    robot.hata_bildir(
                        "Navigasyon beklenmedik şekilde iptal edildi"
                    )
                    hedef = None

                son_hedef = None
                nav2.sonuc = None

            durum = robot.durum.name

        # Aktif navigasyon hedefi varsa
        if nav2.aktif_hedef is not None:

            # Hedef değişmişse veya robot durmalıysa
            if hedef != nav2.aktif_hedef:
                nav2.hedef_iptal()
                son_hedef = None

        # Hareket hedefi yoksa
        elif hedef is None:
            son_hedef = None

        # Yeni hareket hedefi varsa
        elif hedef != son_hedef:

            if nav2.hedef_gonder(hedef):
                son_hedef = hedef

            else:
                with kilit:
                    robot.hata_bildir("Hedef gönderilemedi")
                    durum = robot.durum.name

        son_zaman = simdi

        # Robot durumunu MQTT üzerinden yayınla
        if durum != son_durum:

            if mqtt_var:
                client.publish(
                    "amr/durum",
                    durum,
                    retain=True
                )

            son_durum = durum

        time.sleep(0.1)


# Programı güvenli şekilde kapatma
except KeyboardInterrupt:
    print("Robot kapatılıyor")

finally:

    nav2.hedef_iptal()

    plc.durdur()

    if mqtt_var:
        client.loop_stop()
        client.disconnect()

    if nav2.navigator is not None:
        import rclpy

        nav2.navigator.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()
