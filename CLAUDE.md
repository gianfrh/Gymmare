# Gymmare – memoria del progetto

## Chi sono e come rispondere
- Rispondi in italiano, in modo conciso e preciso.
- Sono un ingegnere elettronico junior: basi solide, poca esperienza su firmware e Linux. Spiega i passaggi non ovvi.
- Se mancano informazioni, chiedile prima di fare ipotesi.

## Il progetto
- PWA "Scheda Allenamento": tutto in `index.html` (HTML+CSS+JS in un file), `sw.js` (cache offline), `manifest.webmanifest`, icone, `img/`.
- Dati della scheda: in `index.html` da `const GROUPS = {` fino a `/* ---------- Stato e salvataggio`.
- Storico: nel localStorage del telefono, chiave `scheda-allenamento-v1`, oggetto `S = {sessions, current, ...}`. Formato uguale al backup ("Esporta"/"Crea file ora").
- `doImport()` in `index.html`: unisce un backup allo storico saltando sedute (per `id`) e pesate già presenti.
- Backup automatico: a fine seduta e quando cambia un dato, l'app salva `gymmare-AAAAMMGG-HHMMSS.json` (`backupAuto()`), mai durante la seduta. Lo scrive nella cartella scelta in Storico (sul telefono `Download/gymmare`, condivisa con Syncthing); se non è stata scelta, lo scarica in Download. Il file contiene lo storico completo, più `creato` (data) e `deleted` (id delle sedute eliminate).
- `pi/`: script e unità systemd per il Raspberry Pi. `aggiorna.py` unisce i backup a `storico.json`; test con `python -m unittest discover pi`.
- La copia principale dello storico è quella sul telefono. Il repo privato `gianfrh/gymmare-dati` era la vecchia sincronizzazione GitHub: ora l'app non ci scrive più.
- L'app è pubblicata con GitHub Pages da `main`. Il repo è pubblico: non metterci mai sedute o pesate vere.
- `tools/notion-rows.js`: converte `storico.json` nelle righe del database Notion "Storico allenamenti".
- Quando modifichi `index.html`, incrementa `VERSION` in `sw.js`.

## Obiettivo in corso: storico su Raspberry Pi con Syncthing
Vedi `docs/ISTRUZIONI-PI.md`.

- Telefono: Android, con Syncthing.
- A casa non c'è Wi-Fi: il Pi è in rete solo quando è acceso l'hotspot del telefono.
- Pi: Raspberry Pi 4, Raspberry Pi OS, Syncthing già installato, raggiungibile in SSH senza password (già configurato per altri progetti).
- Syncthing è obbligatorio: lo uso anche per altri progetti e voglio uniformare.

## Regole di lavoro
- Prima di toccare il Pi, controlla via ssh cosa c'è e mostrami il piano.
- Chiedimi conferma prima di: installare pacchetti, creare o abilitare servizi systemd, modificare la configurazione di Syncthing, cancellare file sul Pi.
- Lavora su un branch, non direttamente su `main`. Scrivi i commit in italiano.
