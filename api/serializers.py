from rest_framework import serializers
from tracker.models import IbuHamil, DataPersalinan, LogHarian
from django.contrib.auth.models import User


# 1. Serializer untuk User (Buat Login)
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'password']
        extra_kwargs = {'password': {'write_only': True}}

# 2. Serializer untuk Ibu Hamil (Buat Registrasi & Update Data)
class IbuHamilSerializer(serializers.ModelSerializer):
    # Kita tambahin field password biar bisa diisi dari Kivy
    password = serializers.CharField(write_only=True)

    class Meta:
        model = IbuHamil
        fields = '__all__'
        extra_kwargs = {'user': {'read_only': True}} # User jadi otomatis, gak perlu diisi manual

    def create(self, validated_data):
        # 1. Ambil password-nya dulu
        password = validated_data.pop('password')
        nik = validated_data.get('nik')
        
        # 2. Buat User baru pake NIK sebagai username
        user = User.objects.create_user(username=nik, password=password)
        
        # 3. Simpan data IbuHamil dan hubungkan ke User tadi
        ibu_hamil = IbuHamil.objects.create(user=user, **validated_data)
        return ibu_hamil

# 3. Serializer Persalinan (Data setelah Lahiran)
class DataPersalinanSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataPersalinan
        fields = '__all__'

# 4. Serializer Log Harian (Buat Upload Foto ML & Makanan)
class LogHarianSerializer(serializers.ModelSerializer):
    class Meta:
        model = LogHarian
        fields = '__all__'