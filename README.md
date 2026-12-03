# Econ Site

Static website for the **UP Economics Research Center, Universidad Panamericana**. The public site is <https://up-economics-research-center.github.io/>.

## How the site is built

- `index.html`, `design/`, and local media define the presentation.
- `content/` contains Decap CMS records. Only records with `published: true` appear publicly.
- `tools/build_site.py` validates editorial records and builds the complete static site into `_site/`.
- `.github/workflows/pages.yml` builds `_site/` and deploys it to GitHub Pages after a change is committed to `main`, on manual deployment, and on a requested twice-hourly schedule for seminar updates. Scheduled execution is best-effort, not a guaranteed 30-minute delivery.
- `admin/` contains the Decap CMS entry point; `oauth-worker/` contains the GitHub sign-in service source.

Build locally with Python 3 (no packages required):

```sh
python3 tools/seminar_sheet.py
python3 tools/build_site.py
python3 -m http.server --directory _site 8000
```

Then open <http://localhost:8000/>. Do not edit generated `_site/` files; change the HTML/CSS or the records they are generated from.

### Missing pages and the public research index

The build creates `/404.html` and `/es/404.html` using the existing navigation, shared styles and editorial footer. Both show an English/Spanish recovery message and links to Home, Research and Publications. GitHub Pages uses the root `404.html` for missing addresses, including nested ones. These pages carry `noindex` and stay out of the sitemap. Edit the message in `templates/not-found.html`; no CMS setup is needed. Language selection from a missing address opens the corresponding fixed 404 page. Each English/Spanish recovery link explicitly selects and remembers its displayed language, even if the visitor previously saved the other language.

The optional `/llms.txt` groups absolute English and Spanish links to public sections, research areas and publications. It updates automatically from the same generated public routes as the sitemap; unpublished or hidden records, old routes, administration and pending legal documents are omitted. It does not change crawler permissions, grant content reuse rights or guarantee inclusion in AI answers. Continue to use `robots.txt` and the sitemap normally.

Python's basic local HTTP server above displays its own error response at missing URLs; it does not emulate GitHub Pages' custom 404 handling. You can inspect `/404.html` and `/es/404.html` directly. Confirm the missing-address HTTP status on GitHub Pages after an authorized deployment. Local verification and remaining hosting limits are recorded in [the technical review](docs/technical-review-2026-10-24/notes.md).

## Using Decap CMS

The CMS is at <https://up-economics-research-center.github.io/admin/>. Editing requires signing in with a GitHub account that has write access to the website repository. This can include organization owners, members with write access, and outside collaborators granted write access.

1. Open `/admin/` and choose **Login with GitHub**.
2. Choose Researchers, Research Areas, Publications, Site Settings, or Home scope and contact.
3. Edit the fields and use the preview pane to review the record. For Researchers, keep the complete name in **Name** and enter the preferred abbreviated form in **Public display name / Nombre público**. If that field is empty, the complete name appears. Publication citations keep their own author names and citation order. Research areas are selected from the existing area list. You do not need to edit HTML or CSS.
4. Save a **Draft**, then move it to **In review** when both languages, sources and media are ready. Saving a draft keeps the public site unchanged. The **Include on website / Mostrar en el sitio** switch controls visibility after publication; it does not approve or publish the draft. Keep it on when updating a public record.
5. Non-administrators need one approval from someone else with repository write access. Administrators may use GitHub's override to merge without that approval, including their own pull requests. This is not self-approval: GitHub does not allow anyone to approve their own PR. Independent editorial review remains recommended. Check that **Build editorial changes** passes before every merge. If you revise the draft, ask the reviewer to review the updated version. Decap's **Ready** status is neither GitHub approval nor a merge.
6. Publish the approved entry, or have an administrator merge its pull request using the exception above. GitHub Pages updates the live site after deployment succeeds. If the build or deployment fails, ask a maintainer to inspect **Actions**.

The bilingual [editor and reviewer guide](https://up-economics-research-center.github.io/admin/editor-guide.html) is available on the published site. Draft builds provide downloadable site files; there is no automatically hosted pull-request preview.

### Seminar information and proposals

The independent `/seminars.html` page and its Spanish version are linked from the header and footer. Edit the introduction, usual schedule, session confirmation note, proposal types and form link in **Home scope, contact and seminar information**. Fill both language fields. The official UP proposal form is in Spanish; the button is labeled Submit a proposal / Envía una propuesta without the removed language qualifier. Its description confirmed the usual monthly schedule on 2026-10-16. Verify changes against the source before editing the schedule. The schedule is edited in Google Sheets as described below. The **Seminars** CMS collection remains available for separate manually reviewed entries; imports never modify those records.


### Edit the seminar schedule in Google Sheets

Open the [schedule workbook](https://docs.google.com/spreadsheets/d/10-ZeGcNtUeQB5wXC0-f6FYuosoiduBeAyMvPtvR1KzI/edit?gid=1187319866#gid=1187319866). **Archivo** is the complete editing source; **Seminario** is an automatic view of sessions dated today or later in Mexico City. **Guía de edición** contains editing instructions and a link for manual refresh. Do not edit the formula output on Seminario. Past sessions stay in Archivo, and undated available slots remain there until confirmed. The original sheet is retained in a hidden backup.

Use **one row per presentation**. Several rows can share one date: the website groups them into one dated session and gives each presentation its own title, speaker, time, duration, room and links. November's thesis presentation and workshop are two rows in one session. Leave unknown times and locations blank. Do not infer them from the general schedule. Existing institutional spelling, including Universidad de Pieura, is preserved.

| Columns | What to edit |
| --- | --- |
| A — Publicar | Checkbox. Checking authorizes publication without a separate website review. Leave available slots/tentative entries unchecked. |
| B — Fecha | A real calendar date, displayed YYYY-MM-DD. This is the only date field. |
| C — Hora (CDMX) | Optional confirmed start time, HH:mm, in Mexico City. |
| D–E — Ponente(s), Institución | Names and confirmed affiliation, shared across languages. |
| F–G — Título (ES), Title (EN) | Title in each language; keep publication/paper titles in their original language when required. |
| H–I — Descripción (ES), Description (EN) | Public descriptions in each language. |
| J–K — Detalles (ES), Details (EN) | Optional public details for this presentation. |
| L — Duración (min) | Optional integer minutes, 1–1440, for this presentation. |
| M–O — Modalidad, Salón / auditorio, Edificio / campus | Format dropdown and confirmed physical location. |
| P — Zoom / conexión | Optional public attendee HTTPS connection link. |
| Q — RSVP / inscripción | Optional independent HTTPS registration link. |
| R — Material | Optional HTTPS link to associated paper/material. |

The website groups presentations automatically by **Fecha**. You do not need to copy, repair or maintain technical IDs when adding rows or changing dates. The old hidden **ID de sesión** column is ignored and may be left untouched or removed. Previously released session links remain unchanged for unchanged dates; new dates receive automatic date-based links. Moving a presentation to another date also moves its link to that date's session.

The sheet rejects invalid dates, invalid times, noninteger durations and non-HTTPS links. It highlights checked rows missing a date or named presentation. Formatting uses a Swiss grid with clear sans-serif typography, black/white surfaces and restrained red accents. The website keeps its approved styling.

**Languages:** interface labels are translated by the site. Each route reads its ES or EN title, description and details. Names, dates, affiliations and links are shared. If a translation is missing, the original text remains visible with the correct language attribute; descriptions/details carry an original-language notice. The importer does not silently generate new translations after edits. Existing English session titles are faithful translations of the supplied Spanish titles. New descriptions remain empty until provided. The three unassociated paper titles stay excluded until their event associations and destination URLs are supplied.

**Links:** Zoom, RSVP and material are independent. Each appears only when its own field contains a valid HTTPS URL, even if the other links are blank. Do not use private host links. The workbook/CSV is public: do not put confidential notes in any column. Unknown time and format appear as To be confirmed / Por confirmar. A known in-person/hybrid session without a room also shows a pending location.

**Updates:** edits to Archivo request deployment through the private institutional Google script, with a separate Google timer every 30 minutes. GitHub's native schedule at minutes 17 and 47 (`17,47 * * * *`) is an additional fallback; pushed and manual deployments remain available. Native GitHub runs have previously arrived hours apart. Neither provider's schedule guarantees delivery within 30 minutes.

The deployment workflow on `main` imports the sheet before each deployment. An edit becomes visible after a **fresh** import and **successful deployment**; reload an already open website page to see it. The browser updates date grouping and filters, not sheet content. The sheet's Seminario view updates on edit and recalculates hourly, independently of website publication.

For an urgent update, follow **Guía de edición → Actualizar ahora**, then **Run workflow → main** in GitHub Actions (requires repository access). Check the run's **Seminar schedule** summary for **fresh**, and confirm deployment succeeded. Active deployments finish before a pending deployment starts; a new trigger does not cancel a manual refresh already running.

This public repository uses the standard `ubuntu-latest` GitHub-hosted runner, so these workflow executions are free under [GitHub’s public-repository runner policy](https://docs.github.com/en/billing/concepts/product-billing/github-actions). GitHub can disable native schedules after 60 days without repository activity; a maintainer should check Actions if updates stop. See [GitHub's schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

The public **Seminar archive / Archivo de seminarios** has an accent-insensitive search across titles, speakers, institutions and descriptions in both languages, a year filter, matching-session count and pagination of six sessions. Filters and page are preserved in the URL, so a filtered archive can be bookmarked or shared. Dates and individual presentation anchors provide direct links; arriving at a hidden archived entry reveals its page. Clearing filters restores the full archive. Without JavaScript, all past sessions remain available in their generated date order; inactive search/pagination controls stay hidden. Search and year options update when a session crosses midnight. The current schedule has no past sessions yet; it is not filled with demonstration history.

Upcoming sessions are ordered nearest first; past sessions newest first. Today's sessions remain upcoming through the Mexico City day. The browser refreshes grouping on opening, midnight and return from sleep/background. Without JavaScript, visitors receive the grouping from the last build.

**Subscribe to the seminar calendar / Suscríbete al calendario de seminarios:** a single subscription covers the Center's published, timed seminars, including newly announced sessions. Choose the language you prefer; `/seminars.ics` and `/es/seminars.ics` contain the same events. Open the subscription in a calendar app, or copy its address and add it by URL in Google Calendar (desktop) or Outlook on the web. The site updates the feeds with each deployment; calendar apps decide when to fetch updates. In Archivo, enter both a confirmed start time and duration for each presentation to include it in the calendar. Published CMS seminars need a valid start time; no end time is assumed. Apart from the calendar app's own account requirements, no account information or email addresses are collected by the site.

**Add to Google Calendar / Agregar a Google Calendar:** each Archivo presentation with a confirmed start time and duration also offers a link to save that one event. The link uses Mexico City time converted to UTC, the current route's language (falling back to the original), and the available room/campus, speaker, details and attendee links. Two presentations on one date remain separate events, even if they start at the same time. This creates an individual copy; use the calendar subscription to receive later updates.

#### Reliable edit-triggered refresh

The private institutional **UP ERC seminar refresh** Google script requests deployment after edits to Archivo and adds an independent 30-minute safety timer, without requiring a running computer. Both triggers were installed on 24 November 2026 (UTC). Its code is in `tools/seminar_refresh.gs`; [setup and recovery instructions](docs/seminar-refresh-setup.md) explain its ownership, failure notifications and automatically issued GitHub App tokens. **No annual personal-token replacement is required.** GitHub's native schedule remains a fallback. Bursts of edits are coalesced for one minute; the independent timer catches changes missed during that short window.

The live Apps Script retries temporary network failures during both token exchange and workflow dispatch. After retries are exhausted, a trigger records the issue in **Executions**. A continuing outage raises a failure notification after 90 minutes and at most once every 24 hours thereafter. Configuration errors and manual runs still report failures immediately. See the [Apps Script update and verification notes](docs/seminar-refresh-setup.md#updating-the-existing-google-script).

The Pages workflow uses `tools/deploy_pages.py` to validate and publish the **exact artifact ID returned by this run's upload**, using GitHub's Pages API and the workflow's OIDC identity. It does not perform the additional artifact-name lookup that intermittently failed even after upload/readiness succeeded. Artifact readiness is bounded to two minutes; publication is monitored for up to ten minutes, with cancellation on timeout or interruption. Failures remain visible rather than silently reporting publication.

**Active authentication — 24 November 2026 (UTC):**

- The organization-owned **UP ERC Seminar Refresh** GitHub App is installed only on this website repository, with Actions read/write and mandatory metadata read. It has no webhook or user-authorization flow.
- The private Google script runs the committed app-authentication source. It signs a short-lived app JWT and requests a fresh installation token for every deployment. Installation tokens expire after about an hour, stay only in memory and are replaced automatically; there is no personal-token fallback.
- The app's client ID, installation ID and signing key are stored only in private Script Properties. Both Google triggers use the immediate notification setting for failures raised by the script. Never put the signing key in the workbook, repository, chat or deployment logs.
- The previous **UP ERC seminar refresh** personal token was revoked and its `GITHUB_ACTIONS_TOKEN` property removed. A second app-triggered deployment succeeded after that retirement. The old **24 November 2027** renewal deadline no longer applies to this integration.
- No non-expiring personal token was issued, and the organization's 366-day personal-token policy remains unchanged. See the [migration evidence](docs/seminar-github-app-2026-11-24.md).
- The app's long-lived signing key must remain private and be rotated if compromised or when ownership changes. Provider outages, app removal and key revocation can still interrupt refreshes; this is automatic token renewal, not a promise of maintenance-free service forever.

#### Maintainer import and recovery

`content/settings/seminar-sheet.json` pins Archivo's public CSV, the named editorial headers and the three legacy date-to-anchor mappings. The importer recognizes the complete header row within the first 10 rows, so removing a decorative heading does not break the import. Preserve the editorial column names; their order may change. The legacy ID column is neither required nor read. The source tab has strict native date/time/duration/link validation through the prepared final row (initially 997). Add more prepared rows and update the view/validation ranges before exceeding the prepared range. Do not point the import at the upcoming-only view: it would erase past sessions from the website archive.

Run `python3 tools/seminar_sheet.py` before `python3 tools/build_site.py`. The importer writes ignored `.seminar-import/feed.json`; the build publishes `/seminars-sheet.json` schema version 2 with the source, timezone, last successful refresh, sessions and nested presentations. Parent IDs depend only on the date and the versioned legacy mappings, not row order, unpublished rows or spreadsheet IDs. Child IDs are deterministic from session, original title, speaker and time. Invalid published presentations and duplicates report their Archivo row and presentation name. The CMS `/seminars.json` feed and `content/seminars/` remain separate and are never overwritten. Imported data is never automatically committed.

A failed CSV fetch or invalid checked row rejects the entire refresh, then tries the last successfully deployed feed from the same source/schema. Recovery retains its last successful timestamp. The **Seminar schedule** job summary reports the **fresh** or **recovered** outcome, timestamp, age in minutes and, on recovery, the source error and next steps. The importer exposes `status` and `age_minutes` as Actions step outputs. A recovered feed is still deployed safely, but the final workflow step marks the run **failed** so old data cannot silently produce green refreshes indefinitely. Correct the reported row or source-access problem and rerun; do not skip unrelated checked rows. GitHub failure notifications depend on each maintainer's notification settings. Without a valid fallback, the importer fails before deployment and the live site stays unchanged. A correctly headed schedule with no checked rows is a valid empty schedule. The schema-1 prototype was never released; schema 2 is the initial structured release.

For offline inspection, `--csv-file /absolute/schedule.csv`, `--fallback-file /absolute/deployed-feed.json` and `--output /temporary/feed.json` accept local inspection files. Do not deploy illustrative inspection data. The real-sheet import and bilingual static build are verified; deployment status is available in GitHub Actions. Full history: [implementation notes](docs/seminar-sheet-2026-11-04.md).

### Adding a publication

Enter the title, author names in citation order, abstract, year, and type. A Reference URL is optional and can point to any page or document that supports the record; it does not need to be a personal website. Add a DOI or canonical publisher page when one exists, select research areas from the existing list, and add a PDF only when the Center has permission to distribute it. The site makes a detail page with the abstract, authors, citation details, topic links, publisher page, and optional PDF download. A paper appears when its `published` field is true and the Pages deployment succeeds.

### Home page, video, and featured paper

In Site Settings, edit the home heading and introduction. The featured-paper relation selects an existing published paper; upload its approved image and add alternative text, credit, and source URL before publishing the image. Without an image, the feature stays hidden. The campus video fields control the YouTube ID, title, poster, poster alternative text, and caption. The player starts muted and automatically when motion is allowed; reduced-motion settings require a click.

### Adding images

Use the CMS media chooser and provide useful alternative text. Confirm permission before uploading files. Do not upload generated or unapproved portraits. The original media register is in `design/assets/media-sources.json`; it is not copied to the public build.

Large approved portraits and research/project photographs have smaller WebP delivery copies in `design/assets/responsive/`. The originals and their CMS fields remain unchanged; CSS still controls framing. After replacing source media, a maintainer can run `python3 tools/generate_responsive_images.py` (authoring only; uses the existing Pillow dependency), then `python3 tools/build_site.py`, and commit the generated copies and manifest with the source update. Production needs no new packages. Missing or stale copies automatically fall back to the original, so editing through the CMS still works. See [the delivery-copy guide](design/assets/responsive/README.md).

### Content review

Keep affiliations, biographies, citations, and contact details accurate and reviewable. Seminar portal records remain internal and are not shown on the public website. The optional Reference URL can point to any supporting source, not only a researcher’s personal site. Leave uncertain entries unpublished and resolve open questions before setting them to published. When a record has a Reference URL, recheck it before changing the related facts.

## Owner setup: GitHub sign-in

These one-time steps require an organization/repository maintainer and access to the Center’s Cloudflare account. Until they are complete, `/admin/` displays a setup notice and editors cannot sign in.

1. Create a **GitHub OAuth App** under the organization. Set its callback URL to `https://YOUR-WORKER.workers.dev/callback`. The Worker handles only the repository’s public content and requests the `public_repo` scope.
2. In `oauth-worker/wrangler.toml`, set `SITE_ORIGIN` to `https://up-economics-research-center.github.io`. Deploy the Worker from the `oauth-worker/` directory using Cloudflare Wrangler.
3. Set the Worker secrets with Wrangler: `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, and a long random `STATE_SIGNING_SECRET`. Never commit these values or put the client secret in Decap configuration.
4. In `admin/config.yml`, replace `backend.base_url` with the deployed Worker origin, for example `https://YOUR-WORKER.workers.dev` (without a trailing slash). Commit and merge this configuration change so GitHub Pages deploys it.
5. Designate at least two separate GitHub accounts for authoring and independent review. Invite the intended people with write access after owner authorization; they must accept. Preserve force-push/deletion protection and the approval requirement for non-administrators. On 20 November 2026 the owner authorized administrators to bypass the approval requirement; do not re-enable administrator enforcement without a new decision. The [release checklist](docs/cms-approval-setup.md) preserves the earlier setup history; this later administrative exception supersedes its administrator-enforcement requirement.
6. After deploying the review workflow, have a non-administrator editor save an authorized correction as a draft and verify that an independent approval is needed to merge it. Administrators have the exception described above. Check the build before publication in either case. Do not publish demo content to check the workflow.

If GitHub returns an access or organization-permission error, ask an organization owner to invite the editor or adjust repository access. Never share OAuth secrets or personal access tokens in commits or chat. To rotate credentials, update the Worker secret bindings and redeploy it; do not add credentials to this repository.

## Design guidance

Team-supplied design resources are saved in [docs/design-references.md](docs/design-references.md). The current comment-by-comment review, including agreed image treatment and the proposed research-area order, is tracked in [docs/editorial-review-2026-10-15.md](docs/editorial-review-2026-10-15.md).

Preserve the existing HTML, shared styles, and local media unless the Center approves a redesign. Keep public copy and paper metadata sourced. Editors should change content fields; the implementation plan and design decisions are in `docs/`.

### Bilingual site and October 2026 editorial changes

English is the default. **EN / ES** switches between complete static pages and remembers the reader's explicit selection when browser storage is available. The same page, research-area query, publication filters and anchor are retained. Spanish routes live under `/es/`; no translation service or account is needed. Links still select a language when storage is unavailable.

In the CMS, fill in the English fields and their **Spanish** companions before publishing. Paper titles, author names and journal names stay in their original language. Keep the complete approved area descriptions; the originals and their sources are archived under `docs/sources/`. The **Home scope, contact and seminar information** collection controls the information moved from About to the home page. Contact details remain in the final home-page block and are linked from the footer; Contact is omitted from the desktop and mobile header. Seminars has an independent page linked from the header and footer.

Research photos have source/license credits. Project photographs are optional; publications can use a relevant freely licensed thematic photograph when no approved first page is available. Set an ongoing project's Article URL to make its title and photograph open the paper. The public `/photo-credits.html` page records the photo attributions, and `/es/photo-credits.html` provides the Spanish version. The supplied Drive image remains pending access; the code supports adding it later without changing the layout. Working papers remain temporarily hidden; approved Policy briefs can appear in the publication archive. A separate working-paper series is deferred.

For local review, build with `python3 tools/build_site.py`, then serve `_site/` as described above. Inspect `/`, `/es/`, People, area pages and publication details. Project instructions prohibit running tests unless requested; this change uses the static build, syntax/path inspection and manual browser review.

News remains hidden from public navigation, search, routes and feeds. Seminars is restored as an independent page in both languages, linked from the header and footer and included in search. The former home-page seminar block and unconfirmed separate student-series concept have been removed. Use **Show News publicly** and **Show Seminars publicly** in Site settings to control visibility. The area-page paper section is titled Publications / Publicaciones.

The optional **Research scope** subtitle field may be left blank to omit that heading. The scope and affiliation paragraphs remain visible. Research areas follow **Display order** consistently across the home page, directory labels, and Research page; the Research grid adapts to three desktop, two tablet, and one mobile column.

### Publication display and temporary visibility

Keep author names in their original citation order in each publication record. Link each UP author with the **Researcher profile** relation (`person_id`). Public lists and detail pages group linked UP researchers first and introduce the remaining coauthors with **with** / **con**; the saved citation order is preserved. Publications appear from newest year to oldest.

In **Site Settings**, **Show working papers publicly** is off and **Show policy briefs publicly** is on. A disabled type stays editable in the CMS but does not generate public lists, filters, search results, JSON entries or detail pages. Enable its switch to restore approved records. The home-page working-paper link follows the working-paper switch.

### Research area pages

All nine areas use **Area page design → Original photo-led reference**. Its area photograph, **Team selection**, project photographs, and **Full publication features for original layout** use locally saved media. Each publication feature links to an existing publication, keeps the complete original narrative in English and Spanish, and can include podcast/blog links. These narratives do not replace the journal abstracts on publication detail pages. Leave **Team selection** empty to show researchers assigned to that area. A nonempty list controls membership and order only; photos and crop always come from People. Without a custom publication feature, the page displays the existing journal abstract. Never invent a project photograph or publication narrative.

Keep **UP Economics Research Center** unchanged in English and Spanish, including both name fields in Site Settings.

Publication titles and optional publication images always open the internal detail page, in the current language. **Abstract and details / Resumen y detalles** opens the same page. The detail page provides a **View article / Ver artículo** button to the canonical publisher or DOI URL, plus a separate PDF download when supplied. This behavior also applies to the Human Capital comparison layout.

The original portrait files shared through Drive were reviewed on October 16. Twelve People portraits now use those originals without recompression; Sergio and Esteban already used the shared resolution. Juan Álvaro retains the approved earlier portrait. All area Team photographs and crops now come from People, including Human Capital. Source files and checksums are recorded internally in `design/assets/media-sources.json`.

In **People**, upload the complete original under **Portrait**. **Portrait framing (percentages)** keeps the file intact and controls the visible rectangle: Left and Top locate its upper-left corner; Width and Height define its size within the original. Each value uses 0–100; Left + Width and Top + Height must not exceed 100. Remove this optional group for automatic framing. When replacing a photograph, reset its old framing and inspect the generated page before publishing. English and Spanish share the same photograph and framing.

The **Submit a proposal / Envía una propuesta** button appears beside **Propose a session**. Edit its destination in **Home scope, contact and seminar information**. The form-language qualifier, completion-time note and seminar questions/email line were removed at editorial review; the general home-page contact remains available. Home navigation buttons share the **Explore research** appearance.

Document previews show complete approved pages or book covers without cropping or color filters. When no approved document image exists, use a distinct, relevant freely licensed photograph with its source and credit; enable Illustrative topic photograph for consistent landscape framing. Research and Publications share the same central image. On desktop, previews align with the adjacent text; on mobile they stack at their natural proportions.

Current projects use one row per project in editorial order. Desktop project photographs align with the title and span the combined title and description height; researcher/presentation notes are excluded. In the CMS, **Image display / Presentación de imagen** defaults to **Photograph — match text height**. Choose **Complete diagram / Gráfico completo** for a chart, word cloud or image containing text that must remain readable. This keeps the whole image visible. On mobile, images stack beneath their text at their natural proportions. A project without an image uses the full row. Gallery squares and uniform People/Team portraits retain their specific framing.

Content links are underlined. Menus, language switches, breadcrumbs and button-like controls use their selection and focus styles instead.

Area-team portraits reuse the saved directory framing; explicitly selected Human Capital reference portraits keep their approved square presentation. The build reads PNG/JPEG/GIF dimensions directly from local assets and includes them in HTML and JSON feeds, so image space is reserved in the correct proportion without additional dependencies. Long area descriptions, project summaries and article narratives share a 78ch reading limit. All page footers use the same configured editorial note; do not remove that note without approval. The Image credits page distinguishes article first pages, journal captures, covers, project images and portraits, and lists only images used in the public build.

### Fechas de publicaciones y Medios

En Publications, la fecha exacta de publicación y su URL de fuente primaria son opcionales. Escribe la fecha como `YYYY-MM-DD` y usa una fuente HTTPS que confirme ese día; no basta conocer el año o la fecha de revisión. El generador rechaza fechas imposibles o futuras. Solo con ambos campos se permite **New / Nueva** durante los primeros 90 días UTC (se retira al cumplir 90 días). El navegador actualiza la etiqueta aunque no se reconstruya el sitio; sin JavaScript queda oculta. No modifica el orden ni la visibilidad de publicaciones. ISBN es opcional para libros.

Media / Medios permite añadir entradas repetibles con título y resumen EN/ES, tipo, medio, URL principal HTTPS, autores comprobados, fecha opcional y relaciones con investigador y publicación. Deja la fecha vacía si no está verificada. Añade la fuente de verificación y revisa ambos idiomas antes de activar la visibilidad y solicitar revisión editorial. El enlace está en el pie; los registros visibles se incluyen en búsqueda y en `media.json` EN/ES. Guardar en el CMS sigue el proceso de aprobación existente y no equivale a publicar remotamente.

En la vista previa de octubre, la fecha del libro de Eugenio es 2026-08-27 según el registro primario ISBN; las fuentes y la limitación de acceso directo se documentan en `docs/editorial-gallery-release-2026-10-19.md`. La fecha del podcast sigue vacía. Las áreas con libros usan el encabezado general Publicaciones, para no presentarlos como artículos de revista.

### Team photographs / Fotografías de Team

People is the single source for each person’s photograph and framing. Edit the photo and crop there once; every research-area Team uses the same settings. Area Team selection controls membership and order only, with no separate photo upload. Older reference-photo metadata and files remain preserved but are no longer displayed. / Cambia la fotografía y el encuadre una sola vez en People: se aplican a todos los equipos. La selección del equipo solo cambia integrantes y orden.


### Avisos legales y miniaturas

Los avisos EN/ES se editan en **Legal notices / Avisos legales**. Privacidad y Términos remiten a las publicaciones oficiales de UP; los textos anteriores se conservan en `docs/legal-drafts-before-official-links-2026-10-21.json`. Cada enlace puede tener una URL alternativa en inglés (`url_en`); si se deja vacía, se usa la URL principal. Los marcadores `{{contact_name}}`, `{{contact_email}}` y `{{official_privacy_url}}` usan los campos compartidos. El estado `draft` y las notas de revisión son internos: ya no generan un aviso público de espera. Mantén el registro de revisión sin inventar una aprobación; para marcar aprobado, registra revisor y fecha. La aplicación del aviso oficial y las autorizaciones de medios siguen documentadas en las notas internas.

Las imágenes de publicaciones pueden ser primeras páginas auténticas o portadas aprobadas, con fuente y crédito. Si falta el documento, usa una fotografía temática distinta, pertinente y con licencia verificada; activa Fotografía temática ilustrativa. Las áreas reutilizan la imagen de Publications; no permiten otra miniatura. No uses capturas de webs editoriales como sustitutos.

La dirección visual y los pendientes documentales están en [las notas de la versión](docs/editorial-gallery-release-2026-10-19.md).


### Policy Briefs and companion briefs

Policy Briefs is an archive category and remains in the type filter even with zero records while its visibility switch is enabled. The two UNICEF briefs were removed from public display at the team’s request; they remain unpublished in the CMS. To add a brief beside an article, first create and approve a Publications record with **Type: Policy brief**, then select it under that article’s **Companion policy brief / Nota de política asociada**. The same brief stays in the archive, appears beside the article on desktop (below it on mobile), and is linked from Research. Leave the relation empty until the association is confirmed; do not infer a companion brief from a similar topic.

### Publication preview permissions

Upload an authentic first-page image, then record **Image reuse status**, a public rights-evidence URL and the license name/link where applicable. Pending is the default: the image remains in source but is omitted from the generated site. When there is no approved first page, choose a relevant freely licensed photograph and enable **Illustrative topic photograph**. Record its creator, source and license; these appear on the footer’s Image credits page. These photos illustrate the subject and do not depict the study participants or location. Publisher webpage captures also require a rights basis; they are not an automatic workaround. Do not put private permission correspondence in public CMS fields.

For project photos, **Photograph focus / Zona principal de la foto** selects top, center or bottom when the title-and-description frame crops the image. Use it to keep the important subject visible.

### Search discovery and optional analytics

The build generates `/sitemap.xml`, `/robots.txt`, complete EN/ES research pages at `/research/<slug>/` and `/es/research/<slug>/`, canonical/language links, sharing previews, structured data and publication citation metadata. Existing `research-area.html?area=...` links redirect in the browser to the matching static page; keep this compatibility route for inbound links. Publication titles retain their original language. Source layouts and assets remain the presentation baseline.

Maintainers manage **Search and analytics / Búsqueda y analítica** in the CMS (`content/settings/discovery.json`). Google/Bing verification values and the Cloudflare beacon token are public identifiers; never enter account passwords, OAuth credentials or Cloudflare API tokens. Changing verification values can change who can verify ownership. Coordinate these edits with the site owner. A blank Cloudflare token disables analytics and its controls. Analytics is enabled only on the configured production hostname and only after an affirmative visitor choice; GPC/DNT signals keep it disabled.

Visitors can reject analytics or revisit **Privacy preferences / Preferencias de privacidad** in the footer. Choices expire after 180 days. Withdrawing acceptance reloads the current page to stop the loaded beacon. Language storage and click-to-play video remain separate; the storage/services page describes them. Measurement covers traffic/performance, not custom download/click events or advertising. See [the setup and maintenance guide](docs/search-and-analytics.md) for account tasks and verification evidence. This implementation does not record institutional approval of legal text.

Local review (22 October): run `python3 tools/build_site.py`, then `python3 -m http.server 8790 --bind 127.0.0.1 --directory _site`. Open http://localhost:8790/. Research publication previews now use 300px width: documents keep their complete proportions and thematic photographs use a 3:2 landscape frame. Research gallery images on phones use a shorter 3:2 frame, capped at 240px tall.

Thematic publication photographs use one consistent 3:2 landscape frame and natural colours in Research and the archive. Choose a distinct image that matches the title and abstract; preserve authentic approved document previews. The selection rationale for each of the 15 photographs is recorded in `docs/publication-image-curation-2026-10-22.json`. These photographs are illustrative and do not identify study participants or sites. Credits remain linked from the footer.

### Research affiliates and faculty login

In People, select **Research affiliate** to place a verified profile under Research affiliates. Edit the glasses project in Research areas → Health Economics → Ongoing research. The student invitation was removed at editorial review; do not restore it without approval. The optional **Faculty portal login URL** in Site settings adds a discreet footer link; Google still controls who can sign in. Changes go live after the approved release is merged and GitHub Pages finishes deploying.

Journal covers may replace illustrative photographs only when permission or an applicable reuse license is recorded for that cover. An article’s open-access license does not by itself establish the rights for the issue cover. Keep the licensed photograph and publisher link until then. The [cover review and request template](docs/journal-cover-review-2026-10-26.md) lists the remaining candidates.


### Temporary bibliographic cards — 26 October 2026

Journal entries use authentic article first-page previews when a verified reuse license permits them; the other entries use original Center-created citation cards while official cover permissions are pending. Five CC BY 4.0 previews are currently selected: PLOS Water, PLOS Global Public Health, PLOS One, Reproductive Health, and the Montepíos paper in Journal of Management and Financial Sciences. The other 15 journal/proceedings entries retain their citation cards. The cards follow the supplied white/black/wine reference and identify the journal, title, complete author names, publisher, year, DOI when available, and a suggested citation. They are labeled as Center bibliographic cards and use no publisher cover artwork or logos. The existing conference contribution is labeled Proceedings. Book and working-paper images are preserved.

Card images are generated from the CMS records with `python3 tools/generate_publication_cards.py --apply`, followed by `python3 tools/build_site.py`. The generator preserves selected licensed article first-page previews. Generation requires Pillow and the Liberation Serif / DejaVu Sans fonts in the author's environment; the production build needs neither Pillow nor system fonts. After changing citation metadata, regenerate before release. Use **Original Center design** and **Center bibliographic card** in the CMS for these cards. Third-party cover images still require a recorded license or permission; never mark them as original Center designs.

The [asset register](docs/publication-card-assets-2026-10-26.json) preserves previous image fields and the exact card text/layout. All previous assets remain available. The approved release includes the cards and the Health invitation/team corrections. Official journal covers remain pending their own permission; the cards are original Center designs, not publisher covers. Release details: [production notes](docs/journal-card-production-2026-10-26.md).

The [open-article preview release](docs/open-article-previews-2026-10-26.md) records the five selected first pages and their publisher license sources. Article previews and official journal covers have separate rights decisions.

Research-area publication titles, preview images and **Read paper / Leer artículo** links go directly to the record’s publisher/DOI destination, with a paper PDF as fallback. Maintain the destination in the publication’s canonical URL field. The Publications archive continues to open the internal abstract-and-details pages; those routes remain available for direct links and search. An area entry without a paper URL or PDF shows its citation without a misleading destination.

### Health image, project collaborators and video thumbnail — 26 October 2026

The glasses project uses the team-supplied illustration extended horizontally with AI at the user's request, displayed with the standard project-photo sizing. The original image is retained. Keep the extension credit and bilingual alternative text when replacing the image. Put external collaborators on a new line beginning **with** in English or **con** in Spanish; the site displays them separately from UP researchers. The land-tenure paper belongs only to Agriculture.

The home video thumbnail uses the existing licensed port photograph to illustrate international trade. Edit **Campus video poster** and its bilingual alternative text in Site Settings; the video ID is independent. Sources and licenses appear on the footer's Image credits page. [Release decisions and validation](docs/health-editorial-release-2026-10-26.md).

### Institutional typography — 26 October 2026

The supplied fonts live under `design/assets/fonts/panamericana/` and `design/assets/fonts/seravek/`. Panamericana supplies content headings; Seravek supplies reading text, plain navigation identification and controls, following the [UP institutional brand reference](https://www.up.edu.mx/marca-institucional/marca/). Both languages and CMS previews use the shared CSS. Original font files and italic/weight variants are retained; matching WOFF2 derivatives are used for the web. Font loading uses local URLs and swap fallbacks, with no external font provider or new build dependency.

The user confirmed institutional web authorization for Seravek. Preserve its supplied desktop agreement and the separate authorization note; do not call the fonts open source. [Font inventory and maintenance notes](design/assets/fonts/README.md). This replaces earlier Manrope/Ubuntu typography decisions; their files remain as historical assets. Existing article images and bibliographic cards retain their approved designs.

The [brand and interface review](docs/brand-interface-review-2026-10-26.md) removes inherited forced bold from ordinary controls, tags, filters and directory names. Main headings use Panamericana Regular; body and interface text use Seravek Regular, with real Medium/Semibold for meaningful emphasis and selected states. The active website red is #8D1838, taken from the supplied institutional artwork on 28 October 2026. These are documented web adaptations, not a claim that the manual specifies a web component library.

### Center identity — current release

Institutional Communications supplied the current temporary identity on 28 October 2026. It supersedes the self-designed text identity published on 26 October. The duplicate university eyebrow remains removed from the hero.

The header and footer use the original red PNG supplied by Institutional Communications, without a school subtitle. Shared CSS controls its responsive size and uses its exact red (#8D1838) for site accents. Preserve the original image; do not regenerate the previous self-designed identity. The white original remains stored for reference. Source and temporary status: [institutional wordmark](docs/institutional-wordmark-2026-10-28.json).

User approval to publish this website identity is recorded separately from any formal institutional identity certification. Historical institutional originals and rejected iterations are retained as reference assets.
