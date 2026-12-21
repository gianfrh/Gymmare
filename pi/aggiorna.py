#!/usr/bin/env python3
"""Aggiorna lo storico di Gymmare con i backup arrivati dal telefono.

Legge i file gymmare-*.json nella cartella sincronizzata da Syncthing, li unisce a
storico.json e li sposta nell'archivio. Syncthing propaga lo spostamento come
cancellazione, quindi i file spariscono anche dal telefono.

Uso: aggiorna.py [--arrivo ~/GymmareSync] [--dati ~/gymmare]
"""
import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

APP = 'scheda-allenamento'


class BackupNonValido(Exception):
    pass


def leggi_data(testo):
    """Data ISO (come '2026-12-16T17:27:18.989Z') -> datetime, oppure None."""
    try:
        d = datetime.fromisoformat(testo)
    except (TypeError, ValueError):
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def leggi_backup(percorso):
    try:
        d = json.loads(Path(percorso).read_text(encoding='utf-8'))
    except (UnicodeDecodeError, ValueError) as e:
        raise BackupNonValido(f'JSON non leggibile: {e}') from e
    if not isinstance(d, dict) or d.get('app') != APP or not isinstance(d.get('sessions'), list):
        raise BackupNonValido('non è un backup di Gymmare')
    return d


def seduta_valida(s):
    return isinstance(s, dict) and isinstance(s.get('id'), str) and s['id'] \
        and leggi_data(s.get('date')) and isinstance(s.get('ex'), dict)


def pesata_valida(w):
    return isinstance(w, dict) and leggi_data(w.get('date')) \
        and isinstance(w.get('kg'), (int, float)) and w['kg'] > 0


def settimana(data):
    """Lunedì della settimana, nel fuso orario del Pi (come fa l'app con quello del telefono)."""
    g = leggi_data(data).astimezone().date()
    return g - timedelta(days=g.weekday())


def lista(d, chiave):
    v = d.get(chiave)
    return v if isinstance(v, list) else []


def unisci(storico, backup):
    """Restituisce (nuovo storico, riepilogo). Non modifica gli argomenti.

    Le sedute già presenti (stesso id) si saltano, come in doImport() dell'app. In più:
    - per ogni settimana vale la pesata più recente, così le correzioni arrivano;
    - si tolgono solo le sedute elencate in 'deleted'. Una seduta che semplicemente manca
      nel backup resta: un telefono azzerato non cancella lo storico.
    I file possono arrivare in disordine: uno più vecchio dell'ultimo già elaborato
    aggiunge ciò che manca, ma non elimina e non ripristina nulla.
    """
    creato, ultimo = leggi_data(backup.get('creato')), leggi_data(storico.get('creato'))
    recente = creato is not None and (ultimo is None or creato >= ultimo)

    sedute = {s['id']: s for s in lista(storico, 'sessions')}
    eliminate = {i for i in lista(storico, 'deleted') if isinstance(i, str)}
    prima = set(sedute)
    nel_backup = {s['id']: s for s in lista(backup, 'sessions') if seduta_valida(s)}

    if recente:
        eliminate |= {i for i in lista(backup, 'deleted') if isinstance(i, str)}
        eliminate -= set(nel_backup)  # eliminata e poi reimportata sul telefono
    for i, s in nel_backup.items():
        if i not in eliminate:
            sedute.setdefault(i, s)
    for i in eliminate:
        sedute.pop(i, None)

    pesi_prima = lista(storico, 'weights')
    pesi = {}
    for w in pesi_prima + [w for w in lista(backup, 'weights') if pesata_valida(w)]:
        k = settimana(w['date'])
        if k not in pesi or leggi_data(w['date']) > leggi_data(pesi[k]['date']):
            pesi[k] = {'date': w['date'], 'kg': w['kg']}

    per_data = lambda x: leggi_data(x['date'])
    nuovo = {
        'app': APP, 'v': 1,
        'creato': backup['creato'] if recente else storico.get('creato'),
        'plan': (backup.get('plan') if recente else None) or storico.get('plan') or backup.get('plan') or '3',
        'sessions': sorted(sedute.values(), key=per_data, reverse=True),
        'weights': sorted(pesi.values(), key=per_data, reverse=True),
        'deleted': sorted(eliminate),
    }
    note = {'aggiunte': len(set(sedute) - prima), 'tolte': len(prima - set(sedute)),
            'pesate': sum(w not in pesi_prima for w in nuovo['weights'])}
    return nuovo, note


def scrivi(percorso, dati):
    """Scrittura sicura: se il Pi si spegne a metà, resta intero il file vecchio o quello nuovo."""
    tmp = percorso.with_name(percorso.name + '.tmp')
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, separators=(',', ':'))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, percorso)


def sposta(file, cartella):
    """Sposta senza mai sovrascrivere: se il nome esiste già, aggiunge un numero."""
    cartella.mkdir(parents=True, exist_ok=True)
    dest, n = cartella / file.name, 1
    while dest.exists():
        dest, n = cartella / f'{file.stem}_{n}{file.suffix}', n + 1
    shutil.move(str(file), str(dest))
    return dest


def carica_storico(percorso, copia):
    """Storico attuale; se è rovinato usa la copia precedente, se manca riparte da vuoto."""
    for p in (percorso, copia):
        if not p.exists():
            continue
        try:
            return leggi_backup(p)
        except BackupNonValido as e:
            print(f'ATTENZIONE: {p.name} rovinato ({e})', file=sys.stderr)
    if percorso.exists() or copia.exists():
        raise SystemExit('Storico e copia precedente illeggibili: non tocco nulla. '
                         'Ripristina storico.json da un file della cartella backup/.')
    return {'app': APP, 'v': 1, 'sessions': [], 'weights': []}


def ordine(file):
    """Dal più vecchio al più recente, usando data e ora nel nome."""
    m = re.match(r'gymmare-(\d{8}-\d{6})', file.name)
    return (m.group(1) if m else '', file.name)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Unisce i backup di Gymmare allo storico')
    ap.add_argument('--arrivo', type=Path, default=Path.home() / 'GymmareSync')
    ap.add_argument('--dati', type=Path, default=Path.home() / 'gymmare')
    a = ap.parse_args(argv)
    storico_f, copia_f = a.dati / 'storico.json', a.dati / 'storico.prec.json'

    file = sorted((f for f in a.arrivo.glob('gymmare-*.json') if f.is_file()), key=ordine)
    if not file:
        print('Nessun file nuovo.')
        return 0
    storico = carica_storico(storico_f, copia_f)
    for f in file:
        try:
            backup = leggi_backup(f)
        except BackupNonValido as e:
            sposta(f, a.dati / 'scartati')
            print(f'{f.name}: scartato, {e}', file=sys.stderr)
            continue
        nuovo, note = unisci(storico, backup)
        if nuovo != storico:
            if storico['sessions'] or storico['weights']:
                scrivi(copia_f, storico)
            scrivi(storico_f, nuovo)
            storico = nuovo
        # Si archivia solo dopo aver salvato lo storico: se qualcosa va storto prima, il file resta e si riprova.
        sposta(f, a.dati / 'backup')
        print(f"{f.name}: {note['aggiunte']} sedute aggiunte, {note['tolte']} tolte, "
              f"{note['pesate']} pesate aggiornate. Totale: {len(storico['sessions'])} sedute.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
