# CLAUDE.md

Media kit di Stefano "Jeko" Guglielmetti, pubblicato su **https://jeko.net** con GitHub Pages
(repo `amicojeko/jeko.net`, push su `main` = pubblicazione tramite GitHub Actions).

Lingua: italiano, sempre. In caso di dubbio sui contenuti (bio, collaborazioni, numeri) fermati
e chiedi a Jeko: niente testi o numeri inventati.

## Come è fatto

- **Jekyll 4** (Ruby 3.3 via rbenv, `.ruby-version`), build in `.github/workflows/pages.yml`.
- Pagine: `index.html` (IT) e `en/index.html` (EN) includono `_includes/kit.html`;
  `foto/` e `en/photos/` includono `_includes/photos.html`. Layout unico `_layouts/default.html`.
- Testi in `_data/i18n.yml` (chiavi `it` / `en`). Segnaposto nei testi: `%DAYS%`, `%START%`,
  `%END%` (non usare `{…}`: rompe Liquid).
- Numeri: `data/snapshots/AAAA-MM.json` (grezzi, uno al mese) → `python3 scripts/kit.py build`
  → `_data/kit.json` (derivati e formattati IT/EN). Mai scrivere a mano in `_data/kit.json`.
- Foto: originali in `_sorgenti/foto/` (fuori da git) → `python3 scripts/photos.py` →
  `assets/photos/` + `_data/photos.yml` (alt, didascalie, credito, flag `hero`/`about` a mano).
- Condivisione/SEO: meta Open Graph e Twitter in `_layouts/default.html`; la descrizione usa i numeri
  di `_data/kit.json`; immagini `assets/brand/og-it.jpg`/`og-en.jpg` da `scripts/og/og.html`.
  `sitemap.xml` e `robots.txt` nella radice.
- Collaborazioni passate: `_data/collaborations.yml` (la sezione appare solo se non è vuota).
- Brand: giallo `#ffdc06`, rosso `#f60000`; loghi in `assets/brand/` ricavati da
  `_sorgenti/logo/logo jeko verticale.svg`. Font: Dela Gothic One + Zen Kaku Gothic New.
- Instagram è la piattaforma principale: prima riga della lavagna, numeri in apertura.

## Comandi

```bash
bundle install                          # prima volta
bundle exec jekyll serve --livereload   # anteprima su http://localhost:4000
python3 scripts/kit.py build            # rigenera _data/kit.json dagli snapshot
python3 scripts/photos.py               # rigenera le foto da _sorgenti/foto/
python3 scripts/og.py                   # rigenera le immagini di condivisione (og-it/og-en.jpg)
```

## Aggiornamento mensile

Skill `aggiorna-media-kit` (`.claude/skills/aggiorna-media-kit/`): legge le dashboard dal Chrome
di Jeko, scrive lo snapshot, mostra l'anteprima e pubblica solo dopo l'OK di Jeko.

## Regole

- Git verso GitHub via HTTPS + `gh` (da WSL l'SSH non funziona).
- Il repo è pubblico: niente ID di account, email private o dati personali nei file.
- DNS di jeko.net su GoDaddy: c'è anche la posta (jeko@jeko.net, info@jeko.net). Mai toccare i
  record MX/TXT esistenti.
