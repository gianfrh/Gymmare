# Gymmare – memoria del progetto

## Chi sono e come rispondere
- Rispondi in italiano, in modo conciso e preciso.
- Sono un ingegnere elettronico junior: basi solide, poca esperienza su firmware e Linux. Spiega i passaggi non ovvi.
- Se mancano informazioni, chiedile prima di fare ipotesi.

## Il progetto
- PWA "Scheda Allenamento": tutto in `index.html` (HTML+CSS+JS in un file), `sw.js` (cache offline), `manifest.webmanifest`, icone, `img/`.
- Dati della scheda: in `index.html` da `const GROUPS = {` fino a `/* ---------- Stato e salvataggio`.
- Storico: nel localStorage del telefono, chiave `scheda-allenamento-v1`, oggetto `S = {sessions, current, ...}`. Formato uguale al backup ("Esporta"/"Scarica file").
- `doImport()` in `index.html`: unisce un backup allo storico saltando sedute (per `id`) e pesate già presenti.
- Sincronizzazione attuale: a fine seduta lo storico viene inviato a GitHub (`storico.json`) dalla sezione "Sincronizzazione su GitHub" (`syncGh`).
- Lo storico sincronizzato è nel repo privato `gianfrh/gymmare-dati` (`storico.json`, chiavi `app, v, plan, sessions, weights`). La copia principale resta quella sul telefono.
- `tools/notion-rows.js`: converte `storico.json` nelle righe del database Notion "Storico allenamenti".
- Quando modifichi `index.html`, incrementa `VERSION` in `sw.js`.

## Obiettivo in corso: spostare tutto su Raspberry Pi con Syncthing
Vedi `docs/ISTRUZIONI-PI.md`.

- Telefono: Android, con Syncthing.
- Pi: Raspberry Pi 4, Raspberry Pi OS, Syncthing già installato, raggiungibile in SSH senza password (già configurato per altri progetti).
- Syncthing è obbligatorio: lo uso anche per altri progetti e voglio uniformare.

## Regole di lavoro
- Prima di toccare il Pi, controlla via ssh cosa c'è e mostrami il piano.
- Chiedimi conferma prima di: installare pacchetti, creare o abilitare servizi systemd, modificare la configurazione di Syncthing, cancellare file sul Pi.
- Lavora su un branch, non direttamente su `main`. Scrivi i commit in italiano.
