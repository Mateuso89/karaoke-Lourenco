"""Cria a versão local do MVP com o MP4 original embutido, sem recodificação."""
import base64
import json
from pathlib import Path
from sys import argv

root = Path(__file__).resolve().parents[1]
source = Path(argv[1]).expanduser() if len(argv)>1 else root / "media/01002.mp4"
video = source.read_bytes()
if video[4:8] != b"ftyp" or source.name != "01002.mp4":
    raise ValueError("Selecione o MP4 original 01002.mp4")
html = (root / "index.html").read_bytes()
marker = b'src="media/01002.mp4"'
if html.count(marker) != 1:
    raise ValueError("Verifique a fonte do player no index.html")
embedded = b'src="data:video/mp4;base64,' + base64.b64encode(video) + b'"'
out = root / "Videoke-Lourenco.html"
for name in ("rufar.wav", "nota-0.wav", "nota-50-99.wav", "nota-100.wav"):
    sound = root / "media" / name
    if sound.is_file():
        html = html.replace(f'src="media/{name}"'.encode(),
                            b'src="data:audio/wav;base64,' + base64.b64encode(sound.read_bytes()) + b'"')
images = {}
for key in ("0-1", "0-2", "50", "60", "70", "80", "90", "100-1", "100-2", "100-3"):
    path = f"media/nota-{key}.png"
    if (root / path).is_file():
        images[path] = "data:image/png;base64," + base64.b64encode((root / path).read_bytes()).decode()
if images:
    html = html.replace(b"<script>", b"<script>window.scoreImages=" + json.dumps(images).encode() + b";", 1)
out.write_bytes(html.replace(marker, embedded))
print(out)
