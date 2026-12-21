"""Test di aggiorna.py: python3 -m unittest discover pi"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import aggiorna

EX = {'bench': [{'kg': 20, 'reps': 8}]}


def seduta(n, giorno):
    return {'id': f's{n}', 'date': f'2026-12-{giorno:02d}T17:00:00.000Z', 'day': 'd1', 'mins': 60, 'ex': EX, 'sc': {}}


def backup(sedute, pesi=(), eliminate=(), creato='2026-12-20T18:00:00.000Z'):
    return {'app': aggiorna.APP, 'v': 1, 'creato': creato, 'plan': '3',
            'sessions': list(sedute), 'weights': list(pesi), 'deleted': list(eliminate)}


class Prova(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.arrivo, self.dati = Path(t.name) / 'arrivo', Path(t.name) / 'dati'
        self.arrivo.mkdir()
        self.dati.mkdir()

    def arriva(self, nome, contenuto):
        testo = contenuto if isinstance(contenuto, str) else json.dumps(contenuto)
        (self.arrivo / nome).write_text(testo, encoding='utf-8')

    def esegui(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return aggiorna.main(['--arrivo', str(self.arrivo), '--dati', str(self.dati)])

    def storico(self):
        return json.loads((self.dati / 'storico.json').read_text(encoding='utf-8'))

    def ids(self):
        return [s['id'] for s in self.storico()['sessions']]

    def nomi(self, cartella):
        return sorted(f.name for f in (self.dati / cartella).glob('*'))

    def test_aggiunge_archivia_e_svuota_arrivo(self):
        (self.dati / 'storico.json').write_text(json.dumps(backup([seduta(1, 1)], creato=None)))
        self.arriva('gymmare-20261220-190000.json', backup([seduta(1, 1), seduta(2, 2)]))
        self.esegui()
        self.assertEqual(self.ids(), ['s2', 's1'])
        self.assertEqual(list(self.arrivo.iterdir()), [])
        self.assertEqual(self.nomi('backup'), ['gymmare-20261220-190000.json'])
        prec = json.loads((self.dati / 'storico.prec.json').read_text())
        self.assertEqual([s['id'] for s in prec['sessions']], ['s1'])

    def test_telefono_azzerato_non_cancella(self):
        self.arriva('gymmare-20261201-190000.json', backup([seduta(1, 1), seduta(2, 2)], creato='2026-12-02T18:00:00Z'))
        self.arriva('gymmare-20261220-190000.json', backup([seduta(3, 20)]))
        self.esegui()
        self.assertEqual(self.ids(), ['s3', 's2', 's1'])

    def test_eliminazione_anche_con_file_in_disordine(self):
        self.arriva('gymmare-20261220-190000.json', backup([seduta(2, 2)], eliminate=['s1']))
        self.esegui()
        self.arriva('gymmare-20261202-190000.json', backup([seduta(1, 1), seduta(2, 2)], creato='2026-12-02T18:00:00Z'))
        self.esegui()
        self.assertEqual(self.ids(), ['s2'])

    def test_seduta_eliminata_e_reimportata(self):
        self.arriva('gymmare-20261220-190000.json', backup([], eliminate=['s1']))
        self.arriva('gymmare-20261221-190000.json', backup([seduta(1, 1)], creato='2026-12-21T18:00:00Z'))
        self.esegui()
        self.assertEqual(self.ids(), ['s1'])
        self.assertEqual(self.storico()['deleted'], [])

    def test_pesata_corretta_nella_settimana(self):
        # Lunedì 14 e mercoledì 16 sono nella stessa settimana, il 7 in quella prima.
        a, b, c = ({'date': f'2026-12-{g}T18:00:00.000Z', 'kg': k} for g, k in (('07', 75.0), ('14', 76.0), ('16', 75.5)))
        self.arriva('gymmare-20261214-190000.json', backup([], [a, b], creato='2026-12-14T18:00:00Z'))
        self.arriva('gymmare-20261216-190000.json', backup([], [a, c], creato='2026-12-16T18:00:00Z'))
        self.esegui()
        self.assertEqual(self.storico()['weights'], [c, a])

    def test_file_non_validi_scartati_gli_altri_no(self):
        self.arriva('gymmare-20261218-190000.json', '{"app":"scheda-all')
        self.arriva('gymmare-20261219-190000.json', {'app': 'altro', 'sessions': []})
        self.arriva('gymmare-20261220-190000.json', backup([seduta(1, 1), {'id': 'rotta'}, None]))
        self.arriva('foto.jpg', 'x')
        self.esegui()
        self.assertEqual(self.ids(), ['s1'])
        self.assertEqual(len(self.nomi('scartati')), 2)
        self.assertEqual([f.name for f in self.arrivo.iterdir()], ['foto.jpg'])

    def test_stesso_nome_non_sovrascrive_archivio(self):
        for n in (1, 2):
            self.arriva('gymmare-20261220-190000.json', backup([seduta(n, n)]))
            self.esegui()
        self.assertEqual(len(self.nomi('backup')), 2)
        self.assertEqual(self.ids(), ['s2', 's1'])

    def test_storico_rovinato_usa_la_copia(self):
        (self.dati / 'storico.json').write_text('{"app":')
        (self.dati / 'storico.prec.json').write_text(json.dumps(backup([seduta(1, 1)])))
        self.arriva('gymmare-20261221-190000.json', backup([seduta(2, 2)], creato='2026-12-21T18:00:00Z'))
        self.esegui()
        self.assertEqual(self.ids(), ['s2', 's1'])

    def test_storico_e_copia_rovinati_si_ferma(self):
        (self.dati / 'storico.json').write_text('{"app":')
        self.arriva('gymmare-20261221-190000.json', backup([seduta(2, 2)]))
        with self.assertRaises(SystemExit):
            self.esegui()
        self.assertEqual(len(list(self.arrivo.iterdir())), 1)
        self.assertEqual((self.dati / 'storico.json').read_text(), '{"app":')


if __name__ == '__main__':
    unittest.main()
