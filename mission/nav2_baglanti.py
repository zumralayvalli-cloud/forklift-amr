
import os
from duraklar import durak_yukle, quaternion


class Nav2Baglanti:

    def __init__(self):
        self.duraklar = durak_yukle()

        self.aktif_hedef = None
        self.son_hedef = None
        self.sonuc = None
        self.navigator = None
        self.iptal_istendi = False

        self.gercek_mod = os.environ.get("NAV2_AKTIF", "0") == "1"

        if self.gercek_mod:
            import rclpy
            from nav2_simple_commander.robot_navigator import BasicNavigator

            if not rclpy.ok():
                rclpy.init()

            self.navigator = BasicNavigator()

            print("[NAV2] Sistem bekleniyor...")
            self.navigator.waitUntilNav2Active()
            print("[NAV2] Sistem hazir")

        else:
            print("[NAV2] Test modu aktif")

    def hedef_gonder(self, hedef):

        if self.aktif_hedef is not None:
            return False

        if hedef not in self.duraklar:
            return False

        durak = self.duraklar[hedef]

        if self.gercek_mod:
            from geometry_msgs.msg import PoseStamped

            pose = PoseStamped()

            pose.header.frame_id = "map"
            pose.header.stamp = self.navigator.get_clock().now().to_msg()

            pose.pose.position.x = durak.x
            pose.pose.position.y = durak.y

            z, w = quaternion(durak.yaw)

            pose.pose.orientation.z = z
            pose.pose.orientation.w = w

            if not self.navigator.goToPose(pose):
                self.sonuc = "HATA"
                return False

        self.aktif_hedef = hedef
        self.sonuc = "BEKLENIYOR"

        print(f"[NAV2] Hedef: {hedef}")
        print(f"[NAV2] Koordinat: {durak.x}, {durak.y}")

        return True

    def sonuc_kontrol(self):

        if not self.gercek_mod:
            return

        if self.aktif_hedef is None:
            return

        if not self.navigator.isTaskComplete():
            return

        from nav2_simple_commander.robot_navigator import TaskResult

        sonuc = self.navigator.getResult()

        if sonuc == TaskResult.SUCCEEDED:
            self.hedefe_ulasildi()

        elif sonuc == TaskResult.CANCELED:
            self.aktif_hedef = None
            self.sonuc = "IPTAL"

        else:
            self.hedef_basarisiz()

        self.iptal_istendi = False

    def hedefe_ulasildi(self):

        if self.aktif_hedef is None:
            return

        self.son_hedef = self.aktif_hedef
        self.aktif_hedef = None
        self.sonuc = "BASARILI"

        print(f"[NAV2] Hedefe ulasildi: {self.son_hedef}")

    def hedef_iptal(self):

        if self.aktif_hedef is None:
            return

        if self.gercek_mod:
            if not self.iptal_istendi:
                self.navigator.cancelTask()
                self.iptal_istendi = True
                self.sonuc = "IPTAL_BEKLENIYOR"

        else:
            self.aktif_hedef = None
            self.sonuc = "IPTAL"

        print("[NAV2] Iptal istendi")

    def hedef_basarisiz(self):
        self.aktif_hedef = None
        self.sonuc = "HATA"

    def durum_bilgisi(self):
        return {
            "aktif_hedef": self.aktif_hedef,
            "son_hedef": self.son_hedef,
            "sonuc": self.sonuc
        }
