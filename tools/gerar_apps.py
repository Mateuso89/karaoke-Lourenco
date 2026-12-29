"""Gera as duas versões portáteis no Mac com o backend fornecido à parte."""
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


def build(source, out, hd=None):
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
        for module in (ROOT / 'tools/sugestoes').glob('*.go'):
            shutil.copyfile(module, work / 'backend' / module.name)
        route = 'case p == "/fila":'
        if handler.read_text().count(route) != 1:
            raise ValueError("Verifique as rotas do backend")
        handler.write_text(handler.read_text().replace(route,
            'case p == "/sugestoes":\n\t\ta.handleSuggestion(w, r)\n\t' + route))
        if hd:
            # O VFS padrão do macOS tenta usar bloqueios AFP ao ler SQLite via
            # SMB. O catálogo já é imutável e somente leitura. Feche o app
            # antes de trocar o arquivo. Preserve o VFS nativo no Windows.
            catalog = work / "backend/catalog.go"
            spec = catalog.read_text()
            marker = 'return u.String() + "?mode=ro&immutable=1'
            if marker not in spec:
                raise ValueError("Verifique o modo de abertura do catálogo")
            catalog.write_text(spec.replace('"os"', '"os"\n    "runtime"', 1).replace(
                marker, 'if runtime.GOOS == "darwin" { return u.String() + "?mode=ro&immutable=1&vfs=unix-none&_pragma=query_only(1)" }\n    '+marker))
            # Na instalação real, a pasta do aplicativo fica ao lado de Musicas.
            paths = work / "backend/media.go"
            original = paths.read_text()
            signature = "func ResolveVideoPath(root, rel string) (string, error) {"
            if original.count(signature) != 1:
                raise ValueError("Confira a versão do backend e a resolução de vídeos")
            paths.write_text(original.replace(signature, signature + """
    if strings.EqualFold(filepath.Base(root), "VideokeLourenco") {
        root = filepath.Dir(root)
    }"""))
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
        if hd:
            import catalogo_hd
            sys.path.insert(0, str(source / "tools"))
            import preparar_catalogo
            catalogo_hd.gerar(hd, out / "dados", preparar_catalogo)
            shutil.copytree(media, out / "media")
        for platform, name in [("macos", "Karaoke.app"), ("windows", "Karaoke.exe")]:
            subprocess.run([sys.executable, script, platform], check=True)
            folder = out / ("Karaoke-Mac" if platform == "macos" else "Karaoke-Windows")
            if hd:
                folder = out
            else:
                folder.mkdir()
            app = work / "dist" / name
            if platform == "macos":
                plist = app / "Contents/Info.plist"
                info = plistlib.loads(plist.read_bytes())
                info.update(CFBundleShortVersionString=version, CFBundleVersion=version)
                plist.write_bytes(plistlib.dumps(info))
                subprocess.run(["codesign", "--force", "--sign", "-", app], check=True)
            shutil.move(str(app), folder / name)
            suggestions = folder / 'dados/sugestoes.csv'
            if not hd:
                shutil.copytree(media, folder / "media")
                demo(folder, source)
            if not suggestions.exists():
                suggestions.write_bytes("Busca;Pedidos;Primeiro pedido;Último pedido\r\n".encode("utf-8-sig"))
            if hd:
                continue
            with ZipFile(folder.with_suffix(".zip"), "w") as archive:
                for path in sorted(folder.rglob("*")):
                    if path.is_file():
                        archive.write(path, path.relative_to(out),
                                      ZIP_STORED if path.suffix == ".mp4" else ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", type=Path, help="Raiz do projeto Go extraído")
    parser.add_argument("--hd", type=Path, help="Pasta HDOKE de origem, somente leitura")
    parser.add_argument("--saida", type=Path)
    args = parser.parse_args()
    out = args.saida or ROOT / ("dist/VideokeLourenco" if args.hd else "dist/demo")
    build(args.backend.resolve(), out.resolve(), args.hd)
