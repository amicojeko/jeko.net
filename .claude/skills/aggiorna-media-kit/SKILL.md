---
name: aggiorna-media-kit
description: Aggiornamento mensile dei numeri del media kit di Jeko (jeko.net). Legge dal Chrome di Jeko, già loggato, Meta Business Suite (Instagram + Facebook), TikTok Studio, YouTube Studio, Google Analytics 4 (paginegiappe.it) e il canale Telegram, scrive lo snapshot del mese, rigenera i dati del sito e, dopo l'OK di Jeko, pubblica. Usala quando Jeko dice "aggiorna il media kit", "aggiorniamo i numeri", "/aggiorna-media-kit" o arriva il promemoria mensile.
---

# Aggiorna media kit

Obiettivo: ogni mese, i numeri di jeko.net devono essere **veri, letti dalle dashboard e
datati**. Mai stimare, arrotondare a mano o "ricordare" un numero: se la dashboard non lo mostra,
il campo resta `null` e il sito non lo fa vedere.

Lingua: italiano. Note e lezioni apprese: `note-piattaforme.md` (in questa cartella): leggile
prima di iniziare e aggiornale alla fine se un'interfaccia è cambiata.

## Cosa cambia e cosa no

Questa skill aggiorna **solo i numeri**. Il sito resta com'è: stessa struttura, stessi testi,
stesse sezioni, stesse metriche.

- File che può scrivere: `data/snapshots/AAAA-MM.json` (nuovo) e `_data/kit.json` (rigenerato da
  `scripts/kit.py build`, mai a mano). Fuori da git: `data/screenshots/`. Se un'interfaccia è
  cambiata, anche `note-piattaforme.md` di questa skill.
- Non tocca: template (`_layouts/`, `_includes/`), testi (`_data/i18n.yml`), CSS, foto,
  collaborazioni, configurazione, script. Se pensi che serva cambiarli, **chiedi a Jeko** e
  fermati: è un lavoro a parte, non l'aggiornamento mensile.
- Niente metriche nuove: lo snapshot ha solo i campi di `_modello.json` (`kit.py check` rifiuta
  i campi in più). Se una dashboard mostra un dato nuovo e interessante, segnalalo a Jeko.
- Niente numeri inventati, stimati, ricordati dal mese prima o calcolati a mano: solo quello che
  la dashboard mostra in quel momento, altrimenti `null`.

## Prima di iniziare

1. **Ambiente.** Il progetto sta in WSL: `/home/jeko/Workspace/media_kit`. Se Claude Code gira su
   Windows, i comandi vanno lanciati con `wsl.exe -d Ubuntu-20.04 -- bash -lc 'cd ~/Workspace/media_kit && …'`.
   Git verso GitHub solo via **HTTPS + gh** (da WSL l'SSH non funziona).
2. **Browser.** Carica in un'unica ToolSearch gli strumenti di Claude in Chrome
   (`tabs_context_mcp, tabs_create_mcp, navigate, get_page_text, find, read_page, computer, javascript_tool`).
   Se il browser non risponde: fermati e dillo a Jeko, non improvvisare.
   Account Google: **jeko@jeko.net** (di solito `/u/1/`), MAI jekolino@gmail.com.
3. **Solo lettura.** In queste dashboard non si clicca niente che modifichi qualcosa (niente
   "Promuovi", "Boost", impostazioni, risposte a commenti). Si cambiano solo filtri di periodo e schede.
4. Crea lo snapshot del mese copiando `data/snapshots/_modello.json` in
   `data/snapshots/AAAA-MM.json` (mese corrente). Se esiste già (secondo giro nello stesso mese),
   sovrascrivilo dopo averlo detto a Jeko.

## Regole sui numeri

- **Finestra: ultimi 30 giorni, da 30 giorni fa a ieri** (es. 10 nov – 9 dic se lanci il 10 dic),
  uguale su tutte le piattaforme. È l'unica finestra della dashboard professionale di Instagram
  (7/14/30/90 giorni), che è la fonte principale. Meta Business Suite: "Last 30 days"; TikTok e
  YouTube: periodo personalizzato; GA4: date nell'URL. Scrivi in `window.start`/`window.end` le date
  usate; se una piattaforma non permette la stessa finestra, annotalo in `notes`.
- **Instagram è la piattaforma più importante per Jeko**: è la prima riga del kit e quella da
  controllare con più cura.
- Follower/iscritti: il totale **ad oggi**.
- Preferisci il numero esatto (tooltip, tabella, vista di dettaglio) a quello abbreviato. Se la
  dashboard mostra solo "12,4K", scrivi 12400 e aggiungi in `notes` "arrotondato dalla dashboard".
- Percentuali demografiche: come le mostra la piattaforma (numeri decimali, es. 34.5).
- Paesi: codice ISO a due lettere (`IT`, `CH`, …), al massimo 5, in ordine. Città: nome come
  scritto dalla piattaforma, al massimo 5.
- In `source` scrivi dove l'hai letto, con i nomi delle voci di menu, es.
  `"Meta Business Suite › Insight › Risultati (Instagram)"`.
- Salva uno screenshot di ogni schermata letta in `data/screenshots/AAAA-MM/` (fuori da git):
  serve a ricontrollare un numero se Jeko lo chiede.

## Raccolta, piattaforma per piattaforma

Per ogni piattaforma: apri la pagina, imposta i 30 giorni, leggi con `get_page_text` o `find`,
fai lo screenshot, scrivi i campi nello snapshot. Le interfacce cambiano: se un percorso non
torna, cerca la voce equivalente, e annota il nuovo percorso in `note-piattaforme.md`.

| Piattaforma | Dove | Campi snapshot |
|---|---|---|
| Instagram | Dashboard per professionisti (`instagram.com/accounts/insights/?timeframe=30`) | `followers`, `reach` ("Visualizzatori"), `views` (**solo la voce "Instagram"**, non il totale che include Facebook), `interactions`, `accounts_engaged`, `profile_visits`; `likes`, `comments`, `saves`, `shares` se visibili |
| Facebook | Meta Business Suite › Insight › Panoramica, entità Facebook, "Last 30 days" | `followers` (da Pubblico), `reach` ("Viewers"), `views`, `interactions` (somma delle serie giornaliere: vedi note) |
| Pubblico IG/FB | Meta Business Suite › Insight › Pubblico | `audience.instagram` / `audience.facebook`: `age`, `gender`, `countries`, `cities` |
| TikTok | TikTok Studio › Analitica › Panoramica (`tiktok.com/tiktokstudio/analytics/overview`), periodo Personalizzato | `followers`, `video_views`, `profile_views`, `likes`, `comments`, `shares` |
| Pubblico TikTok | TikTok Studio › Analytics › Follower (o Spettatori) | `audience.tiktok` |
| YouTube | YouTube Studio › Analytics › Modalità avanzata, periodo Custom (`studio.youtube.com/channel/UCt9Eghtx44u3sQUjtrp97iw/analytics`) | `subscribers` (totale canale, dalla dashboard del canale), `views`, `watch_time_hours`, `avg_view_duration_s` (scheda Coinvolgimento, in secondi), `impressions`, `ctr_pct` (scheda Contenuti); `likes`, `comments`, `shares` dalla Modalità avanzata se disponibili |
| Pubblico YouTube | YouTube Studio › Analytics › Pubblico | `audience.youtube` |
| paginegiappe.it | Google Analytics 4 (`analytics.google.com`, account jeko@jeko.net), proprietà paginegiappe.it, Rapporti › Panoramica / Coinvolgimento › Pagine e schermate | `active_users` (utenti attivi), `views` (visualizzazioni), `sessions`, `avg_engagement_time_s` |
| Pubblico sito | GA4 › Utente › Dettagli demografici (Paese) | `audience.website.countries` (età/genere solo se GA4 li mostra, spesso sono nascosti per soglia) |
| Telegram | pagina pubblica `https://t.me/amicojeko_news` ("N subscribers"): `curl -s https://t.me/amicojeko_news \| grep -o 'tgme_page_extra">[^<]*'` | `subscribers` |

Se una piattaforma chiede di rifare l'accesso, chiedi a Jeko di farlo e aspetta. Se una
piattaforma proprio non risponde, lascia i suoi campi a `null`, scrivilo in `notes` e vai avanti:
il sito mostrerà le altre.

## Calcolo e controllo

```bash
python3 scripts/kit.py contenuti data/snapshots/AAAA-MM.json   # conta ricette, guide, negozi di paginegiappe.it
python3 scripts/kit.py check data/snapshots/AAAA-MM.json       # valida tipi, somme %, fonti
python3 scripts/kit.py build                                   # rigenera _data/kit.json (con confronto sul mese prima)
```

L'engagement rate lo calcola lo script (interazioni ÷ copertura per Instagram/Facebook;
(mi piace + commenti + condivisioni) ÷ visualizzazioni per TikTok/YouTube): non calcolarlo a mano.

Controlli di buon senso prima di mostrarlo a Jeko: variazioni sul mese prima oltre ±30%,
percentuali che non sommano a ~100, paesi senza nome (lo script avvisa: aggiungi il paese a
`COUNTRIES` in `scripts/kit.py`). Ogni anomalia va segnalata, non corretta a occhio.

## Anteprima e checkpoint

1. Avvia il sito in locale: `bundle exec jekyll serve --livereload` (Ruby 3.3 via rbenv,
   `.ruby-version` già presente; la prima volta `bundle install`).
2. Mostra a Jeko, in una tabella breve: per ogni piattaforma il numero principale, i 30 giorni e
   la variazione sul mese prima; le anomalie trovate; i campi rimasti `null` e perché.
3. **Checkpoint unico:** senza l'OK esplicito di Jeko non si pubblica niente.

## Pubblicazione

Dopo l'OK, prima di tutto controlla che siano cambiati solo i file dei numeri:

```bash
git status --porcelain   # ammessi solo: data/snapshots/AAAA-MM.json, _data/kit.json,
                         # .claude/skills/aggiorna-media-kit/note-piattaforme.md
```

Se compare qualsiasi altro file, non pubblicare: mostralo a Jeko e chiedi.

```bash
git add data/snapshots/AAAA-MM.json _data/kit.json
git commit -m "Numeri media kit AAAA-MM"
git push origin main   # GitHub Actions ricostruisce e pubblica jeko.net in 1-2 minuti
```

Poi controlla che l'azione "Pubblica su GitHub Pages" sia verde (`gh run list --limit 1`) e che
jeko.net mostri la nuova data "Dati aggiornati al …" (l'anteprima di condivisione si aggiorna da sola: la descrizione usa i numeri di `_data/kit.json`). Aggiorna `note-piattaforme.md` con ogni
novità sulle interfacce.

## Snapshot

`data/snapshots/_modello.json` è il modello. Struttura:

```json
{
  "month": "2026-12",
  "captured_at": "2026-12-10",
  "window": { "days": 30, "start": "2026-11-10", "end": "2026-12-09" },
  "platforms": {
    "instagram": { "followers": 0, "reach": 0, "...": null, "source": "…", "notes": "" }
  },
  "audience": {
    "instagram": {
      "age": { "18-24": 10.2, "25-34": 30.1 },
      "gender": { "women": 55.0, "men": 45.0 },
      "countries": [{ "code": "IT", "pct": 88.1 }],
      "cities": [{ "name": "Milano", "pct": 9.4 }]
    }
  },
  "paginegiappe": "riempito da scripts/kit.py contenuti"
}
```

Numeri interi per i conteggi, decimali solo per `ctr_pct`, `watch_time_hours` e le percentuali.
