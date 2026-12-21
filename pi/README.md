# Gymmare sul Raspberry Pi

Il telefono salva un backup a ogni seduta, Syncthing lo porta sul Pi e il Pi aggiorna lo storico da solo.

```
App sul telefono -> Download/gymmare -> Syncthing -> ~/GymmareSync -> aggiorna.py -> ~/gymmare/storico.json
                                                                                 -> ~/gymmare/backup/
```

Spostando il file nell'archivio, `aggiorna.py` lo toglie dalla cartella condivisa: Syncthing propaga la
cancellazione e il file sparisce anche dal telefono.

## Cosa c'è sul Pi

| Percorso | Contenuto |
|---|---|
| `~/gymmare/aggiorna.py` | Script che unisce i backup allo storico |
| `~/gymmare/storico.json` | Storico completo, importabile anche nell'app |
| `~/gymmare/storico.prec.json` | Versione precedente dello storico |
| `~/gymmare/backup/` | Tutti i backup ricevuti |
| `~/gymmare/scartati/` | File non validi (la cartella nasce solo se serve) |
| `~/GymmareSync/` | Cartella condivisa, di solito vuota |
| `~/.config/systemd/user/gymmare.path` | Resta in ascolto e avvia il servizio quando arriva un file |
| `~/.config/systemd/user/gymmare.service` | Esegue lo script e termina |

## Installazione

Servono Python 3.11 o successivo e Syncthing già attivo. Non serve `sudo`, tranne per il punto 3 se
il *linger* non è già attivo.

1. Sul Pi, crea le cartelle:
   ```sh
   mkdir -m 700 ~/gymmare ~/GymmareSync
   ```
2. Dal PC, nella cartella del progetto, copia i file:
   ```sh
   scp pi/aggiorna.py pi/gymmare.path pi/gymmare.service gian@raspberrypi.local:gymmare/
   scp pi/stignore.txt gian@raspberrypi.local:GymmareSync/.stignore
   ```
   Per partire da uno storico esistente, copialo in `~/gymmare/storico.json`.
3. Sul Pi, attiva l'ascolto. Con il *linger* attivo parte all'accensione, senza bisogno di accedere:
   ```sh
   cp ~/gymmare/gymmare.path ~/gymmare/gymmare.service ~/.config/systemd/user/
   systemctl --user daemon-reload
   systemctl --user enable --now gymmare.path
   loginctl show-user $USER -p Linger   # se risponde "no": sudo loginctl enable-linger $USER
   ```
4. In Syncthing sul Pi aggiungi la cartella con ID `gymmare`, percorso `~/GymmareSync`, tipo
   **Invia e ricevi**, condivisa con il telefono. Con "Solo ricezione" i file non sparirebbero dal telefono.
5. In Syncthing sul telefono aggiungi la cartella `Download/gymmare` con lo stesso ID e lo stesso tipo.
6. Nell'app: **Storico > Scegli cartella** e seleziona `Download/gymmare`.

Per aggiornare solo lo script basta ricopiare `aggiorna.py`: non serve riavviare nulla.

## Come vengono uniti i dati

- Le sedute già presenti (stesso `id`) vengono saltate.
- Per ogni settimana vale la pesata più recente.
- Vengono tolte solo le sedute eliminate nell'app (elenco `deleted` nel backup). Se il telefono viene
  azzerato, lo storico sul Pi resta.
- Un backup più vecchio dell'ultimo elaborato può aggiungere sedute, ma non eliminarne.

## Controlli

```sh
systemctl --user status gymmare.path                       # deve essere "active (waiting)"
journalctl _SYSTEMD_USER_UNIT=gymmare.service --no-pager   # cosa ha fatto lo script
ls -l ~/gymmare/backup                                     # backup ricevuti
python3 ~/gymmare/aggiorna.py                              # avvio a mano
```

## Se qualcosa non va

- **I backup non arrivano:** controlla che l'hotspot sia acceso e che Syncthing sul telefono sia attivo e
  collegato. Se è tutto a posto ma non arriva nulla, spegni e riaccendi l'hotspot: il 21/12/2026, dopo aver
  aggiunto la cartella, i file sono passati solo quando i due dispositivi si sono ricollegati.
- **"File in attesa" nell'app:** manca il permesso per la cartella. Premi "Crea file ora" e consenti.
- **`gymmare.path` è "failed":** lo script è fallito più volte di fila. Leggi il registro, risolvi e poi
  `systemctl --user reset-failed gymmare.path gymmare.service && systemctl --user start gymmare.path`.
- **Storico da ripristinare:** ogni backup contiene lo storico completo del telefono in quel momento.
  Copia quello che ti serve su `~/gymmare/storico.json`.

## Test

Dalla cartella del progetto: `python -m unittest discover pi`
