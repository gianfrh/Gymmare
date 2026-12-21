# Gymmare: storico su Raspberry Pi

Contesto e regole sono in CLAUDE.md. Il Pi si raggiunge con `ssh gian@raspberrypi.local`, solo quando è
acceso l'hotspot del telefono.

## Decisioni prese (21/12/2026)
- L'app resta su GitHub Pages (repo `gianfrh/Gymmare`). Il Pi non la serve.
- I dati passano solo tra telefono e Pi, con Syncthing. La sincronizzazione GitHub è stata tolta dall'app.
- Il Pi conserva tutti i backup ricevuti.
- Correzioni delle pesate ed eliminazioni delle sedute arrivano anche al Pi.
- Notion automatico: rimandato.
- `gianfrh/gymmare-dati`: non eliminarlo né modificarlo senza conferma. Se ne riparla dopo la prova completa.

## Come funziona
1. L'app scrive `gymmare-<AAAAMMGG-HHMMSS>.json` in `Download/gymmare`, la cartella scelta una volta in
   Storico > "Scegli cartella" (serve Chrome 132 o successivo). Se Android chiede di nuovo il permesso, basta
   consentirlo; se manca, il file resta in attesa fino al salvataggio successivo o a "Crea file ora".
2. Syncthing condivide `Download/gymmare` con `~/GymmareSync` sul Pi (invio e ricezione su entrambi i lati), con il
   filtro di `pi/stignore.txt`.
3. `gymmare.path` vede il file e avvia `gymmare.service`, che esegue `aggiorna.py`: unisce il file a
   `~/gymmare/storico.json` e lo sposta in `~/gymmare/backup/`. Così sparisce anche dal telefono.
   I file non validi finiscono in `~/gymmare/scartati/`; la versione precedente dello storico è `storico.prec.json`.

## Passi
- [x] 1. Codice dell'app e script del Pi, con test sul PC
- [x] 2. Sul Pi: `~/gymmare` (script e storico iniziale da `gymmare-dati`) e `~/GymmareSync` con `.stignore`
- [x] 3. Unità systemd utente in `~/.config/systemd/user`, come per `cruscotto-salute`
- [x] 4. Syncthing, cartella `gymmare`: filtro su entrambi i lati **prima** di condividere, perché `.stignore` non viene sincronizzato
      (sul telefono la cartella è `Download/gymmare`)
- [x] 5. Pubblicazione dell'app (branch unito in `main`)
- [x] 5b. Scrittura diretta in `Download/gymmare` (cache v5): pubblicata, primi backup ricevuti dal telefono il 21/12
- [x] 6. Prova completa: seduta finta sul telefono, storico aggiornato sul Pi, poi eliminazione
- [x] 7. README dell'installazione: `pi/README.md`

## Da decidere
- `gymmare-dati`: tenerlo come archivio o eliminarlo.
- Vecchio token GitHub dell'app: da revocare.
