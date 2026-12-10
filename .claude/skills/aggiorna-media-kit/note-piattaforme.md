# Note sulle piattaforme (aggiornale a ogni giro)

Percorsi e trucchi verificati sul campo. Le interfacce cambiano: se qualcosa non torna, adatta
e scrivi qui la versione nuova con la data.

## Generali
- Claude in Chrome usa il Chrome vero di Jeko, con gli accessi già fatti.
- Google: account jeko@jeko.net (`/u/1/`), mai jekolino@gmail.com.
- Meta: Pagina Facebook "Amicojeko" + Instagram "amicojeko" (stesso Business Suite). Apri
  `business.facebook.com/latest/insights/` e riusa `business_id` e `asset_id` dall'URL che si apre
  (il repo è pubblico: gli ID non si scrivono qui).
- In Business Suite e su Telegram compaiono messaggi privati: non leggerli e non riportarli.

## Instagram (verificato 2026-12-10)
- Fonte principale: `https://www.instagram.com/accounts/insights/?timeframe=30` (Dashboard per
  professionisti). Periodi possibili: 7, 14, 30, 90 giorni (`timeframe=28` viene riportato a 30).
- `get_page_text` restituisce tutto: Visualizzazioni (totale + righe "Instagram" e "Facebook" +
  "Visualizzatori" = reach), Interazioni, Account che hanno interagito, Visite al profilo, Follower.
- Le visualizzazioni totali includono quelle dei reel condivisi su Facebook: nel kit va solo la riga
  "Instagram".
- Il dettaglio mi piace / commenti / salvataggi / condivisioni sul web non c'è: lasciali `null`.
- Pubblico (età, genere, città, paesi): Business Suite › Insight › Audience, entità Instagram
  (`business.facebook.com/latest/insights/people?business_id=…&asset_id=…&platform=Instagram&audience_tab=demographics`).
  Età per fascia = uomini + donne della stessa fascia.

## Meta Business Suite (Facebook, verificato 2026-12-10)
- `business.facebook.com/latest/insights/overview/?asset_id=…&business_id=…` ha la finestra fissa
  "Last 30 days" e il selettore date disabilitato: va bene, è la finestra che usiamo.
- `get_page_text` dà anche le serie giornaliere ("Primary …"): views e interazioni esatte = somma
  della serie. "Viewers" è già un numero esatto.
- Content › Overview (`/latest/insights/content_summary?...&platform=Facebook`) mostra Viewers esatti.
- Follower: Insight › Audience con `platform=Facebook` ("Followers Lifetime").

## TikTok Studio (verificato 2026-12-10)
- `tiktok.com/tiktokstudio/analytics/overview` → menu periodo in alto a destra → "Personalizzato"
  → calendario: freccia indietro, giorno di inizio, freccia avanti, giorno di fine, "Applica".
- I valori sono arrotondati (123K, 1.3K): segnalo in `notes`.
- Scheda "Follower": totale (arrotondato), genere, età, posizioni (i paesi sotto l'1% sono "<1%":
  non riportarli).

## YouTube Studio (verificato 2026-12-10)
- Iscritti totali: pagina Channel insights (`/analytics/hub_overview`), "Total subscribers" esatto.
- Numeri del periodo: "Advanced mode" → Controls › data → Custom; nel campo data scrivi
  "10 Nov 2026" (il formato 10/11/2026 viene letto come 2020) → Apply.
- Metriche: Metrics → spunta Average view duration, poi cerca "Likes", "Comments", "Shares" →
  Apply. La riga "Total" della tabella ha tutti i totali (zoom sulla tabella per leggerli).
- Pubblico: scheda "Audience" (`/analytics/hub_audience`): età, genere, paesi solo su 28 giorni.

## Google Analytics 4 (verificato 2026-12-10)
- Apri `analytics.google.com/analytics/web/`: si apre la proprietà paginegiappe.it; prendi dall'URL
  l'identificativo `aNNNpNNN` (il repo è pubblico: non scriverlo qui).
- Pagine e schermate con date nell'URL:
  `analytics.google.com/analytics/web/#/<aNNNpNNN>/reports/explorer?params=_u.date00%3DAAAAMMGG%26_u.date01%3DAAAAMMGG&r=all-pages-and-screens`
  → riga "Total": Views, Active users, Average engagement time.

## Telegram (verificato 2026-12-10)
- Telegram Web non mostra il numero di iscritti nell'intestazione: usa la pagina pubblica
  `curl -s https://t.me/amicojeko_news | grep -o 'tgme_page_extra">[^<]*'`.
