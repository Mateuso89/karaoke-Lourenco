"""Catálogo HD-OKÊ 34B/11D. Lê apenas listagens, nunca o conteúdo dos vídeos."""
import csv
import os
from pathlib import Path
import re
import sqlite3
from collections import defaultdict, Counter
from contextlib import closing
from difflib import SequenceMatcher


def inventario(hd):
    files = {}
    with os.scandir(hd / 'Musicas') as entries:
        for entry in entries:
            if not entry.name.lower().endswith('.mp4'):
                continue
            if not re.fullmatch(r'[0-9]{5}\.[Mm][Pp]4', entry.name) or not entry.is_file(follow_symlinks=False):
                raise ValueError(entry.name)
            files[entry.name] = entry.stat().st_size
    return files


def ler_pdf(path):
    import pymupdf
    rows = defaultdict(list)
    with pymupdf.open(stream=path.read_bytes(), filetype='pdf') as document:
        for page in document:
            # Posições em pontos das quatro colunas nesta edição impressa.
            lines = [(round(line['bbox'][0]), round(line['bbox'][1]),
                      ''.join(s['text'] for s in line['spans']).strip())
                     for block in page.get_text('dict', flags=0)['blocks']
                     for line in block.get('lines', []) if 120 <= line['bbox'][1] < 743]
            for x, y, code in lines:
                if 155 < x < 190 and code.isdecimal():
                    fields = [s for u, z, s in sorted(lines) if abs(z-y) <= 3 and s and (u < 100 or u > 195)]
                    if len(fields) == 3:
                        rows[code.zfill(5)].append(tuple(fields))
    if not rows:
        raise ValueError('Formato do PDF incompatível')
    return rows


def gerar(hd, destino, pc):
    files = inventario(hd)
    videos = {name[:5]: Path(name) for name in files}
    if not videos or len(files) != len(videos) or min(files.values()) <= 0:
        raise ValueError('Inventário vazio ou arquivos repetidos ou vazios')
    pdf = ler_pdf(next(hd.glob('Lista*/Ordem cantor - Atualizado 34B e 11D.pdf')))
    sheet = pc.ler_planilha(next(hd.glob('Lista*/#Ordem cantor*.xlsx')))
    ini = pc.associar(hd, videos)
    counts = Counter()
    rows, audit = [], []
    def key(text):
        return pc.normalizar(text).replace(' ', '')

    for code, filename in sorted(videos.items()):
        printed = pdf.get(code, [])
        choices = printed or sorted(sheet.get(code, [])) or ini[code]
        source = 'PDF' if printed else 'XLSX' if sheet.get(code) else 'BD.ini'
        counts[source] += 1
        if not choices:
            raise ValueError('Sem referência para ' + code)
        if len(set(choices)) > 1:
            choices = [row for row in choices if any(key(row[1]) == key(data[1]) for data in ini[code])]
            if len(set(choices)) != 1:
                raise ValueError('Código ambíguo: ' + code)
        fields = list(choices[0])
        # Completa textos cortados na margem do PDF só quando o prefixo coincide.
        if printed and len(sheet.get(code, [])) == 1:
            for i, full in enumerate(next(iter(sheet[code]))):
                if key(full).startswith(key(fields[i])) and len(key(full)) > len(key(fields[i])):
                    fields[i] = full.upper() if i == 1 else full.title() if i == 0 else full[:1].upper()+full[1:]
        elif not printed:
            fields = [fields[0].title(), fields[1].upper(), fields[2][:1].upper()+fields[2][1:]]
        if not all(fields):
            raise ValueError('Ficha incompleta: ' + code)
        similar = max((SequenceMatcher(None, key(fields[1]), key(r[1])).ratio() for r in ini[code]), default=0)
        if similar < .8 or len(set(printed)) > 1:
            audit.append((code, fields[1], ' / '.join(r[1] for r in ini[code])))
        rows.append((code, *fields, 'Musicas/'+filename.name, pc.normalizar(' '.join([code, *fields]))))

    destino.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(destino / 'catalogo.sqlite')) as db:
        db.execute('CREATE TABLE musicas (codigo TEXT PRIMARY KEY, cantor TEXT, titulo TEXT, inicio TEXT, caminho TEXT UNIQUE NOT NULL, busca TEXT NOT NULL)')
        db.executemany('INSERT INTO musicas VALUES (?,?,?,?,?,?)', rows)
        db.commit()
        if db.execute('PRAGMA integrity_check').fetchone() != ('ok',):
            raise ValueError('Falha de integridade')
    with (destino / 'conferencia.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['Código', 'Título selecionado', 'Título no BD.ini'])
        writer.writerows(audit)
    print(len(rows), dict(counts), 'Conferir:', len(audit))
