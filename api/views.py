from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from tracker.models import IbuHamil, DataPersalinan, LogHarian
from .serializers import IbuHamilSerializer, DataPersalinanSerializer, LogHarianSerializer

class IbuHamilViewSet(viewsets.ModelViewSet):
    queryset = IbuHamil.objects.all()
    serializer_class = IbuHamilSerializer

    # 1. FITUR MONITORING KADER: /api/ibu-hamil/perlu_follow_up/
    @action(detail=False, methods=['get'])
    def perlu_follow_up(self, request):
        """Mengembalikan daftar ibu hamil yang sudah 3 hari tidak setor log"""
        bumil_aktif = IbuHamil.objects.filter(is_melahirkan=False)
        sasaran_kader = [
            self.get_serializer(bumil).data 
            for bumil in bumil_aktif if bumil.perlu_follow_up()
        ]
        return Response({
            "total_perlu_follow_up": len(sasaran_kader),
            "data": sasaran_kader
        })

    # 2. FITUR STATISTIK ANEMIA: /api/ibu-hamil/statistik/
    @action(detail=False, methods=['get'])
    def statistik(self, request):
        """Menghitung jumlah anemia secara otomatis untuk dashboard"""
        total = self.queryset.count()
        anemia_berat = sum(1 for b in self.queryset if b.status_anemia == "Anemia Berat")
        anemia_sedang = sum(1 for b in self.queryset if b.status_anemia == "Anemia Sedang")
        anemia_ringan = sum(1 for b in self.queryset if b.status_anemia == "Anemia Ringan")
        
        return Response({
            "total_ibu": total,
            "rincian_anemia": {
                "berat": anemia_berat,
                "sedang": anemia_sedang,
                "ringan": anemia_ringan,
                "normal": total - (anemia_berat + anemia_sedang + anemia_ringan)
            }
        })

class PersalinanViewSet(viewsets.ModelViewSet):
    queryset = DataPersalinan.objects.all()
    serializer_class = DataPersalinanSerializer

    # 3. FITUR REWARD: /api/persalinan/cek_reward/
    @action(detail=False, methods=['get'])
    def rekap_reward(self, request):
        """Melihat siapa saja yang sudah melahirkan dan berhak dapat 25rb"""
        penerima = DataPersalinan.objects.filter(reward_diberikan=False)
        return Response({
            "pesan": "Daftar Ibu yang baru melahirkan dan belum menerima reward 25rb",
            "jumlah": penerima.count(),
            "daftar": [p.ibu.nama for p in penerima]
        })

class LogHarianViewSet(viewsets.ModelViewSet):
    queryset = LogHarian.objects.all()
    serializer_class = LogHarianSerializer

    # Memastikan log terbaru muncul paling atas
    def get_queryset(self):
        return LogHarian.objects.all().order_by('-timestamp')