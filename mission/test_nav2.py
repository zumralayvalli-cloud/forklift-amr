
from gorev_yoneticisi import GorevYoneticisi
from nav2_baglanti import Nav2Baglanti

robot = GorevYoneticisi()
nav2 = Nav2Baglanti()

# TEST 1 - Alma noktasına gitme
robot.gorev_al(2, 1)
robot.baslat_izni = True
robot.adim(1.1)

assert robot.hareket_hedefi() == "A2"
print("TEST 1 BASARILI")

# TEST 2 - Kapıya gitme
robot.qr_okundu("ALIM2")
robot.adim(2.1)

assert robot.hareket_hedefi() == "KAPI1"
print("TEST 2 BASARILI")

# TEST 3 - Kapıda izin bekleme
robot.qr_okundu("KAPI1")

assert robot.hareket_hedefi() is None
print("TEST 3 BASARILI")

# TEST 4 - Bırakma noktasına gitme
robot.plc_rx(2, 1, 2, 5)

assert robot.hareket_hedefi() == "B1"
print("TEST 4 BASARILI")

# TEST 5 - Acil durdurma
robot.acil_durdur()

assert robot.hareket_hedefi() is None
robot.devam_et()

assert robot.hareket_hedefi() == "B1"
print("TEST 5 BASARILI")

# TEST 6 - Dönüş kapısına gitme
robot.qr_okundu("BIRAK1")
robot.adim(2.1)

assert robot.hareket_hedefi() == "KAPI2"
print("TEST 6 BASARILI")

# TEST 7 - Başlangıca dönüş
robot.qr_okundu("KAPI2")

assert robot.hareket_hedefi() is None
robot.plc_rx(2, 1, 2, 5)

assert robot.hareket_hedefi() == "START"
robot.qr_okundu("BASLA")

assert robot.durum.name == "IDLE"
print("TEST 7 BASARILI")

# TEST 8 - Navigasyon hedefi ve sonucu
assert nav2.hedef_gonder("A2") is True
assert nav2.hedef_gonder("B1") is False

nav2.hedefe_ulasildi()

assert nav2.sonuc == "BASARILI"
assert nav2.son_hedef == "A2"
print("TEST 8 BASARILI")

# TEST 9 - Navigasyon iptali
nav2.hedef_gonder("B1")
nav2.hedef_iptal()

assert nav2.aktif_hedef is None
assert nav2.sonuc == "IPTAL"
print("TEST 9 BASARILI")

# TEST 10 - Navigasyon hatası
nav2.hedef_gonder("A2")
nav2.hedef_basarisiz()

assert nav2.aktif_hedef is None
assert nav2.sonuc == "HATA"
print("TEST 10 BASARILI")

print("\nTUM TESTLER BASARILI!")
