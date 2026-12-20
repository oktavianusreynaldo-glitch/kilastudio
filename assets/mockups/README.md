# Custom Mockup Templates (Opsional)

Secara default, **Agent Photo Editor** sudah otomatis menggambar mockup studio kaos oversize hitam & putih sendiri.

Jika kamu ingin desain harian langsung ditempel ke **foto kaos/model asli Kila Lifewear**:
1. Taruh file foto kaos polos kualitas HD (disarankan 1080×1080 atau 1200×1200 PNG) di folder ini dengan nama persis:
   - `tee_black.png` (kaos hitam polos / model pakai kaos hitam polos)
   - `tee_white.png` (kaos putih polos / model pakai kaos putih polos)
2. *(Opsional)* Buat file `placement.json` di folder ini untuk mengatur area tempel sablon (koordinat rasio `0.0` – `1.0`):

```json
{
  "black": { "x": 0.31, "y": 0.24, "w": 0.38, "h": 0.45 },
  "white": { "x": 0.31, "y": 0.24, "w": 0.38, "h": 0.45 }
}
```

Begitu file-file itu di-push ke GitHub, Agent Photo Editor akan langsung memakainya setiap pagi!
