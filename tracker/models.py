from django.db import models
from django.contrib.auth.models import User

# --- DATA IBU HAMIL ---
class IbuHamil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nama = models.CharField(max_length=100)
    nik = models.CharField(max_length=16, unique=True)
    alamat = models.TextField()
    umur_ibu = models.IntegerField()
    umur_kehamilan_minggu = models.IntegerField()
    jenis_komplikasi = models.TextField(blank=True, null=True)
    wilayah = models.CharField(max_length=50) # Untuk 13 wilayah + 1 luar
    hb_terakhir = models.FloatField(default=12.0)
    is_melahirkan = models.BooleanField(default=False) # Switcher ke form persalinan
    tanggal_masuk = models.DateTimeField(auto_now_add=True)

    @property
    def status_anemia(self):
        if self.hb_terakhir < 8: return "Berat"
        elif 8 <= self.hb_terakhir <= 9.9: return "Sedang"
        elif 10.1 <= self.hb_terakhir <= 10.9: return "Ringan"
        return "Normal"

# --- DATA PERSALINAN (REKAP AKHIR) ---
class DataPersalinan(models.Model):
    ibu = models.OneToOneField(IbuHamil, on_delete=models.CASCADE)
    nama_ayah = models.CharField(max_length=100)
    nik_ayah = models.CharField(max_length=16)
    nomor_kk = models.CharField(max_length=16)
    tanggal_persalinan = models.DateTimeField()
    jenis_persalinan = models.CharField(max_length=50) # Normal/Operasi
    sebab_operasi = models.TextField(blank=True)
    tempat_persalinan = models.CharField(max_length=100)
    bbl_gram = models.FloatField() # Berat Bayi Lahir
    pbl_cm = models.FloatField()   # Panjang Bayi Lahir
    jenis_kelamin = models.CharField(max_length=10)
    anak_ke = models.IntegerField()
    nama_bayi = models.CharField(max_length=100, blank=True)
    rencana_kb = models.CharField(max_length=100)

# --- ABSENSI & MACHINE LEARNING ---
class LogHarian(models.Model):
    ibu = models.ForeignKey(IbuHamil, on_delete=models.CASCADE)
    foto_makanan = models.ImageField(upload_to='nutrisi/')
    foto_ttd = models.ImageField(upload_to='ttd/') # Face + Object Detection
    is_ttd_valid = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)