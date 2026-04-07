from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

# --- DATA IBU HAMIL (Saat Hamil) ---
class IbuHamil(models.Model):
    # Pilihan wilayah sesuai requirement 13 + 1
    WILAYAH_CHOICES = [
        ('WILAYAH_1', 'Wilayah 1'), ('WILAYAH_2', 'Wilayah 2'), ('WILAYAH_3', 'Wilayah 3'),
        ('WILAYAH_4', 'Wilayah 4'), ('WILAYAH_5', 'Wilayah 5'), ('WILAYAH_6', 'Wilayah 6'),
        ('WILAYAH_7', 'Wilayah 7'), ('WILAYAH_8', 'Wilayah 8'), ('WILAYAH_9', 'Wilayah 9'),
        ('WILAYAH_10', 'Wilayah 10'), ('WILAYAH_11', 'Wilayah 11'), ('WILAYAH_12', 'Wilayah 12'),
        ('WILAYAH_13', 'Wilayah 13'), ('LUAR', 'Luar Wilayah'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nama = models.CharField(max_length=100)
    nik = models.CharField(max_length=16, unique=True)
    alamat = models.TextField()
    no_hp = models.CharField(max_length=15)
    umur_ibu = models.IntegerField()
    umur_kehamilan_minggu = models.IntegerField()
    jenis_komplikasi = models.TextField(blank=True, null=True)
    wilayah = models.CharField(max_length=50, choices=WILAYAH_CHOICES)
    
    # Data Medis untuk Dashboard Grafik
    hb_awal = models.FloatField(default=0.0)
    hb_terakhir = models.FloatField(default=0.0)
    mengalami_perdarahan = models.BooleanField(default=False) # Untuk grafik perdarahan
    
    is_melahirkan = models.BooleanField(default=False) 
    tanggal_masuk = models.DateTimeField(auto_now_add=True)

    @property
    def status_anemia(self):
        if self.hb_terakhir == 0: return "Belum Cek"
        if self.hb_terakhir < 8: return "Anemia Berat"
        elif 8 <= self.hb_terakhir <= 9.9: return "Anemia Sedang"
        elif 10.1 <= self.hb_terakhir <= 10.9: return "Anemia Ringan"
        return "Normal"

    @property
    def hb_naik(self):
        return self.hb_terakhir > self.hb_awal

    # Logika Notifikasi Kader (3 Hari tidak setor)
    def perlu_follow_up(self):
        last_log = self.logharian_set.order_by('-timestamp').first()
        if not last_log:
            # Jika baru daftar dan > 3 hari belum pernah setor
            return (timezone.now() - self.tanggal_masuk).days >= 3
        
        selisih = timezone.now() - last_log.timestamp
        return selisih.days >= 3

    def __str__(self):
        return f"{self.nama} - {self.wilayah}"


# --- DATA PERSALINAN (Setelah Melahirkan) ---
class DataPersalinan(models.Model):
    ibu = models.OneToOneField(IbuHamil, on_delete=models.CASCADE, related_name='persalinan')
    nama_ayah = models.CharField(max_length=100)
    nik_ayah = models.CharField(max_length=16)
    nomor_kk = models.CharField(max_length=16)
    
    tanggal_persalinan = models.DateField()
    jam_persalinan = models.TimeField()
    jenis_persalinan = models.CharField(max_length=50) # Normal / Operasi
    sebab_operasi = models.TextField(blank=True, null=True)
    tempat_persalinan = models.CharField(max_length=100)
    
    # Data Bayi Lengkap
    bbl_gram = models.FloatField() # Berat Bayi Lahir
    pbl_cm = models.FloatField()   # Panjang Bayi Lahir
    lika_cm = models.FloatField(verbose_name="Lingkar Kepala")
    lida_cm = models.FloatField(verbose_name="Lingkar Dada")
    jenis_kelamin = models.CharField(max_length=15, choices=[('L', 'Laki-laki'), ('P', 'Perempuan')])
    anak_ke = models.IntegerField()
    nama_bayi = models.CharField(max_length=100, blank=True)
    rencana_kb = models.CharField(max_length=100)
    
    reward_diberikan = models.BooleanField(default=False) # Tracking reward 25rb

    @property
    def is_bblr(self):
        """Bayi Berat Lahir Rendah (< 2500 gram) untuk grafik"""
        return self.bbl_gram < 2500


# --- ABSENSI & MACHINE LEARNING (Kivy App) ---
class LogHarian(models.Model):
    ibu = models.ForeignKey(IbuHamil, on_delete=models.CASCADE)
    
    # Setor Menu Makan (1x sehari)
    foto_makanan = models.ImageField(upload_to='nutrisi/%Y/%m/%d/', blank=True, null=True)
    analisis_nutrisi = models.JSONField(blank=True, null=True) # Hasil AI
    
    # Setor TTD (2x sehari - PMO)
    foto_ttd = models.ImageField(upload_to='ttd/%Y/%m/%d/', blank=True, null=True)
    is_ttd_valid = models.BooleanField(default=False) # Hasil ML Face + Object
    
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Log Harian"