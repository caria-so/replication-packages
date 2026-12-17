# S2: Deghi, breadcrumb and specification table in a plain fetch and in the rendered fetch

- finding in the paper: section 6, smaller facts ("Facts behind JavaScript")
- claim: "Deghi shows its breadcrumb and specification table only after the page's JavaScript runs; a plain download of the same page has neither"
- inputs: the saved Deghi pages, both copies: **withheld**; hashes in `hashes/raw_pages_sha256.txt`. The plain copies are the void first recall sample of the crawl (`deghi_s2_plainhttp_recall_v1`, 200 pages, plain HTTP, kept as evidence; see `setup/crawl_report.md`); the rendered copies are the crawl proper (Chrome).
- script: `analysis/build_smaller_facts.py` (function `s2`); runs only in the private repository. URLs and true/false only: no HTML in this file

The claim rests on the pages that exist in both copies: **54** URLs of the plain sample were also saved by the rendered crawl. Plain copies: engine {'httpx': 54}, fetched 2026-12-02 to 2026-12-02; rendered copies: engine {'chrome-render': 54}, fetched 2026-12-03 to 2026-12-05.

## Definitions

- **breadcrumb present**: the harness's page reader finds a breadcrumb trail in the copy (the same reader that built the saved records).
- **specification table present**: the harness's page reader finds at least one label/value pair in the page's specification block (before any site-level filtering).

## Summary

| breadcrumb, plain | breadcrumb, rendered | spec table, plain | spec table, rendered | pages |
|---|---|---|---|---|
| false | true | false | true | 53 |
| false | false | false | false | 1 |

Plain copy has neither breadcrumb nor specification table: 54 of 54. Rendered copy has both: 53 of 54. Pages where neither copy has either: 1 (marked in the table).

## Pages

| # | URL | breadcrumb, plain | breadcrumb, rendered | spec table, plain | spec table, rendered | note |
|---|---|---|---|---|---|---|
| 1 | https://www.deghi.it/accappatoio-con-cappuccio-e-tasche-100-tessuto-cotone-colore-grigio-taglia-l-gold | false | true | false | true |  |
| 2 | https://www.deghi.it/applique-17x13-cm-con-spot-orientabile-in-metallo-bianco-opaco-e-base-effetto-legno | false | true | false | true |  |
| 3 | https://www.deghi.it/applique-da-esterno-9x8-cm-in-alluminio-pressofuso-nero-opaco-zero | false | true | false | true |  |
| 4 | https://www.deghi.it/armadio-battente-228x240h-cm-5-ante-reversibili-con-soft-close-cashmere-e-maniglione-mercure-jessie | false | true | false | true |  |
| 5 | https://www.deghi.it/bocca-di-erogazione-pezzo-di-ricambio-paffoni-per-articolo-sk006cr70-cm-175 | false | true | false | true |  |
| 6 | https://www.deghi.it/cestino-portapane-23x16-cm-in-bamb-naturale | false | true | false | true |  |
| 7 | https://www.deghi.it/cestino-portarifiuti-7-litri-in-metallo-nero-con-pedale-e-cesto-estraibile-ednha | false | true | false | true |  |
| 8 | https://www.deghi.it/colonna-lavanderia-145-6-x-210h-cm-con-portalavatrice-e-portabiancheria-con-appendiabiti-cashmere-e-antracite-rubik | false | true | false | true |  |
| 9 | https://www.deghi.it/colonna-lavanderia-in-legno-grigio-briscola | false | true | false | true |  |
| 10 | https://www.deghi.it/colonna-portascope-40x188h-cm-antracite-con-2-ante-lavya | false | true | false | true |  |
| 11 | https://www.deghi.it/lavatoio-jollywash-colavene-45x50x86h-cm-con-cestello-portabiancheria-e-tavola-lavapanni-bianco-opaco | false | true | false | true |  |
| 12 | https://www.deghi.it/mensola-70x18-cm-in-legno-grigio-con-ripiani-antracite-multipla | false | true | false | true |  |
| 13 | https://www.deghi.it/mensola-portaoggetti-60-cm-in-alluminio-nero-opaco-arya | false | true | false | true |  |
| 14 | https://www.deghi.it/mobile-multiuso-116-cm-bianco-con-ante-e-cassetto-timoti | false | true | false | true |  |
| 15 | https://www.deghi.it/mobile-multiuso-80x112h-cm-noce-brera-con-2-ante-cashmere-lucido-historic-brown | false | true | false | true |  |
| 16 | https://www.deghi.it/mobile-porta-tv-180x40h-cm-a-terra-o-sospeso-tortora-opaco-kayros | false | true | false | true |  |
| 17 | https://www.deghi.it/orologio-da-parete-rotondo-51-cm-effetto-metallo-con-mappamondo- | false | true | false | true |  |
| 18 | https://www.deghi.it/piantana-h150-cm-diametro-20-cm-in-metallo-oro | false | true | false | true |  |
| 19 | https://www.deghi.it/piantana-portarotolo-66h-cm-in-metallo-cromo-con-riserva | false | true | false | true |  |
| 20 | https://www.deghi.it/piantana-portarotolo-e-portascopino-in-acciaio-e-resina-cromato-hibiscus-di-gedy | false | true | false | true |  |
| 21 | https://www.deghi.it/piantana-portasciugamani-e-portarotolo-gedy-in-cromall-e-acciaio-cromato-art | false | true | false | true |  |
| 22 | https://www.deghi.it/piletta-click-clack-universale-85-h-cm-e-tappo-in-ceramica-nero-opaco | false | true | false | true |  |
| 23 | https://www.deghi.it/plafoniera-led-rotonda-40-cm-in-metallo-nero-e-dettagli-effetto-legno | false | true | false | true |  |
| 24 | https://www.deghi.it/plain-mensolone-sospeso | false | false | false | false | neither copy has either |
| 25 | https://www.deghi.it/porta-spazzolino-in-ceramica-stile-shabby-chic-gedy-amelie | false | true | false | true |  |
| 26 | https://www.deghi.it/portarotolo-coperto-in-acciaio-inox-e-cromall-nero-felce-di-gedy | false | true | false | true |  |
| 27 | https://www.deghi.it/portasalviette-45-cm-in-acciaio-inox-cromo-ande-di-gedy | false | true | false | true |  |
| 28 | https://www.deghi.it/portasalviette-60-cm-accorciabile-in-acciaio-inox-e-cromall-gedy-olimpo | false | true | false | true |  |
| 29 | https://www.deghi.it/portasalviette-60-cm-in-acciaio-inox-bianco-opaco-tonga-di-gedy | false | true | false | true |  |
| 30 | https://www.deghi.it/portasalviette-a-muro-30-cm-in-acciaio-inox-e-cromall-oro-rosa-tonga-di-gedy | false | true | false | true |  |
| 31 | https://www.deghi.it/portasalviette-ad-anello-in-acciaio-inox-oro-opaco-tonale-di-gedy | false | true | false | true |  |
| 32 | https://www.deghi.it/portasapone-a-muro-in-acciaio-cromato-e-vetro-satinato-linea-plaza | false | true | false | true |  |
| 33 | https://www.deghi.it/portasapone-da-appoggio-verde-e-bamb-thea-di-gedy | false | true | false | true |  |
| 34 | https://www.deghi.it/portasapone-dappoggio-gedy-in-ottone-e-alluminio-cromato-lounge | false | true | false | true |  |
| 35 | https://www.deghi.it/portascopino-da-appoggio-bianco-opaco-kira-di-gedy | false | true | false | true |  |
| 36 | https://www.deghi.it/portascopino-da-muro-in-acciaio-inox-nero-flip-di-gedy | false | true | false | true |  |
| 37 | https://www.deghi.it/portascopino-dappoggio-in-resina-celeste-seventy-di-gedy | false | true | false | true |  |
| 38 | https://www.deghi.it/portascopino-dappoggio-in-resina-color-tortora-seventy-di-gedy | false | true | false | true |  |
| 39 | https://www.deghi.it/portascopino-dappoggio-in-resina-verde-menta-chanelle-di-gedy | false | true | false | true |  |
| 40 | https://www.deghi.it/portaspazzolini-d-appoggio-in-resina-grigio-opaco-seventy-di-gedy | false | true | false | true |  |
| 41 | https://www.deghi.it/portaspazzolini-in-acciaio-inox-e-vetro-satinato-tonga-di-gedy | false | true | false | true |  |
| 42 | https://www.deghi.it/portaspazzolino-d-appoggio-in-pietra-artificiale-effetto-marmo-bianco-marmory | false | true | false | true |  |
| 43 | https://www.deghi.it/scarpiera-60x173h-cm-rovere-gold-con-anta-reversibile-cannettata-judith | false | true | false | true |  |
| 44 | https://www.deghi.it/scarpiera-60x87h-cm-in-legno-bianco-con-quattro-ripiani-boos | false | true | false | true |  |
| 45 | https://www.deghi.it/scarpiera-81x186h-cm-con-4-ante-in-legno-color-grigio-ardesia-sharps | false | true | false | true |  |
| 46 | https://www.deghi.it/scrivania-angolare-140x120-cm-rovere-e-bianco-con-fori-passacavi-anta-e-cassetto-con-serratura-zealand | false | true | false | true |  |
| 47 | https://www.deghi.it/set-2-appendini-55-cm-in-acciaio-inox-cromato-gedy | false | true | false | true |  |
| 48 | https://www.deghi.it/set-2-cubi-pensili-28x29h-cm-in-legno-bronzo-clary | false | true | false | true |  |
| 49 | https://www.deghi.it/set-2-sgabello-in-tessuto-patchwork-multicolor-con-base-in-metallo-cromo-conuro | false | true | false | true |  |
| 50 | https://www.deghi.it/set-lampada-a-sospensione-a-3-luci-e-2-applique-con-12-deviatori-inclusi-in-metallo-bianco | false | true | false | true |  |
| 51 | https://www.deghi.it/set-lampada-da-soffitto-2-applique-a-luce-naturale-in-alluminio-nero-goffrato | false | true | false | true |  |
| 52 | https://www.deghi.it/sgabello-contenitore-40-cm-in-polipropilene-mostarda-elior | false | true | false | true |  |
| 53 | https://www.deghi.it/sgabello-in-polipropilene-grigio-con-cuscino-acton | false | true | false | true |  |
| 54 | https://www.deghi.it/tavolo-da-esterno-150x80-cm-in-metallo-con-top-a-doghe-in-polipropilene-nero-blane | false | true | false | true |  |
