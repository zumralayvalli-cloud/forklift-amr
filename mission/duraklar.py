"""Durak koordinatlarını okur (tek kaynak: ros/forklift_sim/config/duraklar.yaml).

Kullanım:
    from duraklar import durak_yukle, quaternion

    duraklar = durak_yukle()
    a1 = duraklar["A1"]
    print(a1.x, a1.y, a1.yaw)          # 1.9 6.5 1.5708
    z, w = quaternion(a1.yaw)          # Nav2 hedefindeki orientation.z ve .w

Komut satırından tabloyu görmek için:
    python3 mission/duraklar.py

ROS gerektirmez; Mac'te de çalışır (PyYAML gerekli: pip install pyyaml).
Başka bir dosya kullanmak için DURAK_DOSYASI ortam değişkenini verin.
"""

import math
import os
from collections import namedtuple

import yaml

VARSAYILAN_DOSYA = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "ros", "forklift_sim", "config", "duraklar.yaml",
))

Durak = namedtuple("Durak", "ad x y yaw qr qr_konum bolge bolge_konum")


def durak_yukle(dosya=None):
    """Durakları {ad: Durak} sözlüğü olarak döndürür (dosyadaki sırayla)."""
    dosya = dosya or os.environ.get("DURAK_DOSYASI") or VARSAYILAN_DOSYA
    with open(dosya, encoding="utf-8") as f:
        veri = yaml.safe_load(f)
    sonuc = {}
    for ad, d in veri["duraklar"].items():
        x, y = float(d["x"]), float(d["y"])
        sonuc[ad] = Durak(
            ad=ad,
            x=x,
            y=y,
            yaw=float(d.get("yaw", 0.0)),
            qr=d.get("qr"),
            qr_konum=tuple(float(v) for v in d.get("qr_konum", (x, y))) if d.get("qr") else None,
            bolge=d.get("bolge"),
            bolge_konum=tuple(float(v) for v in d["bolge_konum"]) if d.get("bolge") else None,
        )
    return sonuc


def quaternion(yaw):
    """Düzlemde dönüş açısını (radyan) ROS'un kullandığı (z, w) çiftine çevirir."""
    return math.sin(yaw / 2.0), math.cos(yaw / 2.0)


def qr_den_durak(qr_metni, duraklar=None):
    """Okunan QR metninden (ör. 'ALIM2') durak adını (ör. 'A2') bulur; yoksa None."""
    duraklar = duraklar or durak_yukle()
    for d in duraklar.values():
        if d.qr == qr_metni:
            return d.ad
    return None


if __name__ == "__main__":
    print(f"Kaynak: {VARSAYILAN_DOSYA}\n")
    print(f"{'Durak':6s} {'x':>6s} {'y':>6s} {'yaw':>8s}   {'QR':7s} istasyon")
    for d in durak_yukle().values():
        istasyon = f"{d.bolge} {d.bolge_konum}" if d.bolge else "-"
        print(f"{d.ad:6s} {d.x:6.2f} {d.y:6.2f} {d.yaw:8.4f}   {d.qr or '-':7s} {istasyon}")
