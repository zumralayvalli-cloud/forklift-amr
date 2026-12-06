
class Nav2Baglanti:

    def __init__(self):
        self.aktif_hedef = None
        self.son_hedef = None
        self.sonuc = None

    def hedef_gonder(self, hedef):
        if hedef is None:
            return False

        if self.aktif_hedef is not None:
            return False

        self.aktif_hedef = hedef
        self.sonuc = "BEKLENIYOR"

        print(f"[NAV2] Hedef gönderildi: {hedef}")
        return True

    def hedefe_ulasildi(self):
        if self.aktif_hedef is None:
            return

        print(f"[NAV2] Hedefe ulaşıldı: {self.aktif_hedef}")

        self.son_hedef = self.aktif_hedef
        self.aktif_hedef = None
        self.sonuc = "BASARILI"

    def hedef_iptal(self):
        if self.aktif_hedef is not None:
            print(f"[NAV2] Hedef iptal edildi: {self.aktif_hedef}")

            self.aktif_hedef = None
            self.sonuc = "IPTAL"

    def hedef_basarisiz(self):
        self.aktif_hedef = None
        self.sonuc = "HATA"

    def durum_bilgisi(self):
        return {
            "aktif_hedef": self.aktif_hedef,
            "son_hedef": self.son_hedef,
            "sonuc": self.sonuc
        }
