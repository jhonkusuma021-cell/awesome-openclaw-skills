# Petualangan Bimo – program video

Video cerita anak vertikal (Shorts 1080×1920) yang digambar dengan Python (Pillow + numpy) dan dirangkai dengan ffmpeg.

- `render_ep1.py` – perangkat gambar dasar seri (karakter Bimo, latar, subtitle). Dipakai ulang oleh episode berikutnya.
- `ep3/` – Episode 3 "Keliling Peta": `naskah.md`, `lines.txt` (narasi per adegan), `render.py`.

## Membuat ulang satu episode
```bash
pip install edge-tts pillow numpy
cd bimo-video/ep3 && mkdir -p audio
i=0; while IFS= read -r l; do i=$((i+1)); edge-tts --voice id-ID-GadisNeural --rate=-8% --pitch=+8Hz --text "$l" --write-media audio/s$i.mp3; done < lines.txt
python3 render.py
```
Hasilnya `bimo_keliling_peta.mp4`. Butuh akses jaringan ke `speech.platform.bing.com` untuk suara narator.
