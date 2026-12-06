
import os
import math

# Mac üzerinde test modu
os.environ["NAV2_AKTIF"] = "0"

from gorev_yoneticisi import GorevYoneticisi
from nav2_baglanti import Nav2Baglanti
from rota_planlayici import shortest_path
from duraklar import durak_yukle, quaternion


robot = GorevYoneticisi()
nav2 = Nav2Baglanti()
duraklar = durak_yukle()


# TEST 1 - İstasyon koordinatları
for nokta in [
    "START", "A1", "A2", "A3",
    "B1", "B2", "B3", "KAPI1", "KAPI2"
]:
    assert nokta in duraklar
    assert math.isfinite(duraklar[nokta].x)
    assert math.isfinite(duraklar[nokta].y)
    assert math.isfinite(duraklar[nokta].yaw)

print("TEST 1 BASARILI - Koordinatlar")


# TEST 2 - Bütün taşıma rotaları
for a in range(1, 4):
    for b in range(1, 4):
        mesafe, rota = shortest_path(f"A{a}", f"B{b}")

        assert mesafe is not None
        assert rota[0] == f"A{a}"
        assert rota[-1] == f"B{b}"
        assert "KAPI1" in rota
        assert "KAPI2" in rota
        assert rota.index("KAPI1") < rota.index("KAPI2")

print("TEST 2 BASARILI - 9 farkli rota")


# TEST 3 - Geçersiz istasyon
assert shortest_path("A9", "B3") == (None, [])

print("TEST 3 BASARILI - Gecersiz istasyon")


# TEST 4 - Görev ve başlangıç izni
assert robot.gorev_al(2, 3)

robot.adim(1.1)
assert robot.hareket_hedefi() is None

robot.plc_rx(2, 3, 2, 2)
robot.adim(1.1)

assert robot.hareket_hedefi() == "A2"

print("TEST 4 BASARILI - Gorev baslatma")


# TEST 5 - Yanlış QR
robot.qr_okundu("ALIM1")

assert robot.hareket_hedefi() == "A2"

print("TEST 5 BASARILI - Yanlis QR")


# TEST 6 - Palet alma
robot.qr_okundu("ALIM2")
robot.adim(2.1)

assert robot.hareket_hedefi() == "KAPI1"
assert robot.yuklu is True

print("TEST 6 BASARILI - Palet alma")


# TEST 7 - Kapı izni
robot.qr_okundu("KAPI1")

assert robot.hareket_hedefi() is None

robot.plc_rx(2, 3, 1, 5)
assert robot.hareket_hedefi() is None

robot.plc_rx(2, 3, 2, 5)
assert robot.hareket_hedefi() == "B3"

print("TEST 7 BASARILI - Kapi izni")


# TEST 8 - Acil durdurma
robot.acil_durdur()

assert robot.hareket_hedefi() is None

robot.devam_et()

assert robot.hareket_hedefi() == "B3"

print("TEST 8 BASARILI - Acil stop durumu")


# TEST 9 - Palet bırakma
robot.qr_okundu("BIRAK3")
robot.adim(2.1)

assert robot.hareket_hedefi() == "KAPI2"
assert robot.yuklu is False

print("TEST 9 BASARILI - Palet birakma")


# TEST 10 - Başlangıca dönüş
robot.qr_okundu("KAPI2")

assert robot.hareket_hedefi() is None

robot.plc_rx(2, 3, 2, 5)

assert robot.hareket_hedefi() == "START"

robot.qr_okundu("BASLA")

assert robot.durum.name == "IDLE"

print("TEST 10 BASARILI - Gorev tamamlama")


# TEST 11 - Navigasyon hedefi
assert nav2.hedef_gonder("A2") is True
assert nav2.hedef_gonder("B3") is False

nav2.hedefe_ulasildi()

assert nav2.sonuc == "BASARILI"
assert nav2.son_hedef == "A2"

print("TEST 11 BASARILI - Navigasyon sonucu")


# TEST 12 - Navigasyon iptali
assert nav2.hedef_gonder("B3")

nav2.hedef_iptal()

assert nav2.aktif_hedef is None
assert nav2.sonuc == "IPTAL"

print("TEST 12 BASARILI - Navigasyon iptali")


# TEST 13 - Navigasyon hatası
assert nav2.hedef_gonder("A2")

nav2.hedef_basarisiz()

assert nav2.aktif_hedef is None
assert nav2.sonuc == "HATA"

print("TEST 13 BASARILI - Navigasyon hatasi")


# TEST 14 - Geçersiz navigasyon hedefi
assert nav2.hedef_gonder("A9") is False
assert nav2.aktif_hedef is None

print("TEST 14 BASARILI - Gecersiz hedef")


# TEST 15 - Quaternion kontrolü
for durak in duraklar.values():
    z, w = quaternion(durak.yaw)
    assert math.isclose(z*z + w*w, 1.0)

print("TEST 15 BASARILI - Yon hesaplama")


print("\n==========================")
print("15/15 TEST BASARILI!")
print("==========================")
