# Istruzioni per la sessione locale: Gymmare su Raspberry Pi

Incolla questo come primo messaggio nella sessione di Claude Code aperta nella cartella del progetto,
oppure scrivi solo: "Leggi docs/ISTRUZIONI-PI.md e procedi".

---

Repo: GitHub gianfrh/Gymmare (pubblico), clonato nella cartella corrente; branch principale main.
Il contesto del progetto e le regole sono in CLAUDE.md.

Pi: si raggiunge con `ssh <ALIAS_O_UTENTE@IP>` (sostituisci; chiave già configurata). Verifica subito con
`ssh -o BatchMode=yes <...> "echo ok"`.

Architettura da realizzare:
1. Telefono: a fine seduta e quando cambia un dato (pesate ecc.), l'app scarica in automatico un file
   gymmare-<AAAAMMGG-HHMMSS>.json (stesso formato di "Esporta/Scarica file") nella cartella Download.
   Il download non deve disturbare la seduta in corso.
2. Syncthing sul telefono condivide la cartella Download con il Pi, con filtro (.stignore):
   `!gymmare-*.json` e poi `*`.
3. Pi: un servizio systemd (path unit o inotify) vede i file nuovi nella cartella Syncthing, li unisce
   a uno storico.json principale (stessa logica di doImport: salta sedute e pesate già presenti) e poi
   cancella i file elaborati, così la cancellazione si propaga anche al telefono.

Prima di scrivere codice chiedimi:
a) se il Pi deve anche servire l'app (serve HTTPS per la PWA: per esempio Tailscale);
b) se deve aggiornare Notion in automatico (tools/notion-rows.js);
c) se togliere la sincronizzazione GitHub o tenerla come backup.

Storico esistente: è nel repo privato gianfrh/gymmare-dati (storico.json, 20 sedute dal 5/10 al 14/12/2026,
4 pesate; scritto dalla sync GitHub dell'app). Usalo come storico.json iniziale sul Pi. Le sedute più recenti
che sono solo sul telefono arriveranno con il primo file esportato e verranno unite.
Non cancellare né modificare gymmare-dati senza chiedermelo.

Infine documenta l'installazione sul Pi in un README.
