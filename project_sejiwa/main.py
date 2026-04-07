import cv2
import requests
import os
import json # TAMBAHAN: Untuk bungkus data analisis_nutrisi
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.uix.label import Label
from kivy.uix.button import Button

class CameraPreview(Image):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Buka Kamera
        self.capture = cv2.VideoCapture(0)
        Clock.schedule_interval(self.update, 1.0/30.0)

    def update(self, dt):
        ret, frame = self.capture.read()
        if ret:
            # --- DETEKSI WARNA MERAH (SIMULASI OBAT TTD) ---
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            lower_red = (0, 100, 100)
            upper_red = (10, 255, 255)
            mask = cv2.inRange(hsv, lower_red, upper_red)
            
            has_obat = cv2.countNonZero(mask) > 500 

            # Update status di UI Utama
            App.get_running_app().root.update_status(has_obat)

            # Tampilkan ke Kivy
            buf = cv2.flip(frame, 0).tobytes()
            texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
            texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
            self.texture = texture

class RootWidget(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        
        # UI: Kamera
        self.camera_view = CameraPreview()
        self.add_widget(self.camera_view)
        
        # UI: Status
        self.status_label = Label(
            text="MENCARI OBAT TTD...", 
            size_hint_y=0.1, 
            color=(1, 0, 0, 1),
            bold=True
        )
        self.add_widget(self.status_label)
        
        # UI: Tombol
        self.btn_setor = Button(
            text="Obat Tidak Terdeteksi", 
            size_hint_y=0.2, 
            disabled=True
        )
        self.btn_setor.bind(on_press=self.ambil_dan_setor)
        self.add_widget(self.btn_setor)

    def update_status(self, has_obat):
        if has_obat:
            self.status_label.text = "OBAT TERDETEKSI! SIAP SETOR"
            self.status_label.color = (0, 1, 0, 1)
            self.btn_setor.disabled = False
            self.btn_setor.text = "AMBIL FOTO & KIRIM KE MAMA"
            self.btn_setor.background_color = (0, 0.7, 0, 1)
        else:
            self.status_label.text = "PASTIKAN OBAT TTD TERLIHAT DI KAMERA"
            self.status_label.color = (1, 0, 0, 1)
            self.btn_setor.disabled = True
            self.btn_setor.text = "Obat Tidak Terdeteksi"
            self.btn_setor.background_color = (0.5, 0.5, 0.5, 1)

    def ambil_dan_setor(self, instance):
        ret, frame = self.camera_view.capture.read()
        if ret:
            # 1. Folder Temp
            folder_temp = 'temp_kivy'
            if not os.path.exists(folder_temp):
                os.makedirs(folder_temp)

            # 2. Simpan file
            nama_file = f"setor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            path_lengkap = os.path.join(folder_temp, nama_file)
            
            cv2.imwrite(path_lengkap, frame)
            
            # 3. Kirim ke server
            self.kirim_ke_server(path_lengkap)

    def kirim_ke_server(self, file_path):
        url = "http://127.0.0.1:8000/api/log-harian/"
        
        # PERBAIKAN: Bungkus data ke JSON string
        data_nutrisi = {
            "info": "Setor via Kivy App",
            "deteksi": "Warna Merah TTD",
            "waktu_lokal": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        payload = {
            "ibu": 1, # ID Fitri Dyah
            "is_ttd_valid": True,
            "analisis_nutrisi": json.dumps(data_nutrisi) # Ini yang bikin Django Happy!
        }
        
        try:
            with open(file_path, 'rb') as f:
                files = {'foto_ttd': f}
                self.status_label.text = "MENGIRIM KE SERVER MAMA..."
                response = requests.post(url, data=payload, files=files)
            
            if response.status_code == 201:
                self.status_label.text = "BERHASIL! DATA SUDAH MASUK"
                self.status_label.color = (0, 1, 0, 1)
                
                # Auto Delete
                if os.path.exists(file_path):
                    os.remove(file_path)
            else:
                self.status_label.text = f"GAGAL: {response.status_code}"
                print(f"Error Detail: {response.text}")
                
        except Exception as e:
            self.status_label.text = "KONEKSI ERROR / SERVER MATI"
            print(f"Error: {e}")

class SejiwaApp(App):
    def build(self):
        self.title = "Sejiwa Du Gemas - Absen TTD"
        return RootWidget()

if __name__ == '__main__':
    SejiwaApp().run()