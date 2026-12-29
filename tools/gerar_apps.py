"""Gera as duas demonstrações locais no Mac com o backend fornecido à parte."""
import argparse
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]


def demo(folder, source):
    videos = folder / "Musicas"
    videos.mkdir()
    entries = []
    for code, artist, title in [
        ("01002", "Aviões do Forró e Banda Calypso", "Agora Chora"),
        ("01003", "Trio Lua Nova", "Último Forró da Noite"),
        ("01004", "Lia do Sertão", "Saudade na Varanda"),
    ]:
        shutil.copyfile(ROOT / "media/01002.mp4", videos / f"{code}.mp4")
        entries.append(f"[{code}]\nArquivo={code}.mp4\nArtista={artist}\nMusica={title}\n"
                       "Inicio=Sei que nada vai fazer você voltar\n")
    ini = folder / "BD.ini"
    ini.write_text("".join(entries), encoding="cp1252")
    subprocess.run([sys.executable, source / "tools/preparar_catalogo.py", folder], check=True)
    ini.unlink()


def build(source, out):
    html = (ROOT / "index.html").read_text(encoding="utf8")
    version = re.search(r"MVP (\d+\.\d+\.\d+)", html)[1]
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"Use --saida com uma pasta vazia: {out}")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name in ("go.mod", "go.sum", "main.go", "selecionar_pasta.go"):
            shutil.copyfile(source / name, work / name)
        shutil.copytree(source / "backend", work / "backend")
        # Evita truncamento no envio direto de arquivos pelo macOS.
        handler = work / "backend/app.go"
        handler.write_text(handler.read_text().replace(
            "http.ServeContent(w, r, info.Name(), info.ModTime(), f)",
            "http.ServeContent(w, r, info.Name(), info.ModTime(), io.NewSectionReader(f, 0, info.Size()))",
        ))
        (work / "tools").mkdir()
        script = work / "tools/empacotar_portatil.py"
        shutil.copyfile(source / "tools" / script.name, script)
        # A rota de mídia do servidor aceita apenas nomes nota-*.
        (work / "index.html").write_text(html.replace("media/rufar.wav", "media/nota-rufar.wav"), encoding="utf8")
        media = work / "media"
        media.mkdir()
        for asset in (ROOT / "media").glob("nota-*"):
            if asset.suffix in (".wav", ".png"):
                shutil.copyfile(asset, media / asset.name)
        shutil.copyfile(ROOT / "media/rufar.wav", media / "nota-rufar.wav")
        subprocess.run(["go", "test", "-trimpath", "./..."], cwd=work, check=True)
        out.mkdir(parents=True, exist_ok=True)
        for platform, name in [("macos", "Karaoke.app"), ("windows", "Karaoke.exe")]:
            subprocess.run([sys.executable, script, platform], check=True)
            folder = out / ("Karaoke-Mac" if platform == "macos" else "Karaoke-Windows")
            folder.mkdir()
            app = folder / name
            shutil.move(str(work / "dist" / name), app)
            if platform == "macos":
                plist = app / "Contents/Info.plist"
                info = plistlib.loads(plist.read_bytes())
                info.update(CFBundleShortVersionString=version, CFBundleVersion=version)
                plist.write_bytes(plistlib.dumps(info))
                subprocess.run(["codesign", "--force", "--sign", "-", app], check=True)
            shutil.copytree(media, folder / "media")
            demo(folder, source)
            with ZipFile(folder.with_suffix(".zip"), "w") as archive:
                for path in sorted(folder.rglob("*")):
                    if path.is_file():
                        archive.write(path, path.relative_to(out),
                                      ZIP_STORED if path.suffix == ".mp4" else ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", type=Path, help="Raiz do projeto Go extraído")
    parser.add_argument("--saida", type=Path, default=ROOT / "dist/demo")
    args = parser.parse_args()
    build(args.backend.resolve(), args.saida.resolve())
