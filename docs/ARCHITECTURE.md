# Comment Demografia est construite

Ces notes s'adressent à qui veut comprendre ce qu'il y a sous le capot,
réutiliser le code ou proposer une amélioration. Rien ici n'est nécessaire
pour se servir de l'application.

## D'un fichier ONU à une page web

```mermaid
flowchart TD
    OWID[(Our World in Data<br/>extractions CSV de WPP 2024)] --> ETL[scripts/fetch_data.py]
    WB[(Banque mondiale<br/>libellés FR/EN des pays)] --> ETL
    ETL -- "validation stricte" --> CSV[(data/*.csv)]
    GH[GitHub Actions<br/>cron semestriel + manuel] --> ETL
    ETL -- commit --> CSV
    CSV --> APP[app.py + views/]
    APP --> CLOUD[Streamlit Community Cloud]
    PUSH[push sur main] --> CI[CI : ruff + pytest]
    CI -- "si succès" --> REL[bump VERSION, tag,<br/>release GitHub]
```

Les données viennent des Nations unies. Le script `scripts/fetch_data.py`
télécharge deux extractions CSV publiées par Our World in Data, les fusionne et
les valide, puis écrit les fichiers dans `data/`. La Banque mondiale n'est
sollicitée que pour les noms de pays, en français et en anglais. L'application,
elle, ne lit que ces CSV : aucune requête réseau à l'exécution.

## Pourquoi les données sont figées dans le dépôt

L'application démarre en un instant, ne tombe pas quand un site source est
indisponible, et l'historique des révisions reste consultable dans Git. Il n'y
a ni clé d'API ni quota à gérer côté Streamlit Cloud. La contrepartie, des
données actualisées deux fois par an, est acceptable : l'ONU ne publie une
nouvelle révision des Perspectives de la population mondiale que tous les deux
ans environ.

## La source : ONU WPP 2024, via Our World in Data

Les *World Population Prospects* sont le jeu de données démographiques de
référence au niveau mondial. L'extraction d'Our World in Data sert de canal de
téléchargement stable, documenté et sans clé :

- `grapher/births-and-deaths-projected-to-2100.csv`
- `grapher/population-with-un-projections.csv`

La révision 2024 (juillet 2024) est la plus récente ; l'ONU a repoussé la
révision 2026 à 2027. Le WPP fournit des effectifs annuels de naissances et de
décès par pays, là où la Banque mondiale ne diffuse que des taux bruts, qu'il
faudrait multiplier par la population. Il apporte aussi les projections du
scénario médian jusqu'en 2100, ce qui donne à l'application sa dimension
prospective.

Le référentiel des pays (noms français et anglais, régions) vient de l'API de
la Banque mondiale, sans clé. Les 21 territoires couverts par le WPP mais
absents de ce référentiel (Guadeloupe, Taïwan, Jersey...) sont décrits dans le
dictionnaire `EXTRA_TERRITORIES` du script ETL.

## Estimations, projections et bascules

Le CSV final porte un booléen `projected`, vrai au-delà de 2023. Toute
l'interface s'appuie dessus : pointillés des graphiques, mentions
« projection ONU » de la carte, détection de bascule.

`flip_year()` ne retient que les bascules **durables**, celles où le solde reste
négatif jusqu'au bout de la série. Un déficit ponctuel suivi d'un retour à
l'excédent (Rwanda 1994, Royaume-Uni 1976, pics de la COVID) n'en est pas une,
et l'application ne le présente pas comme tel.

## Une clé de jointure : l'ISO3

Le code ISO3 (`FRA`, `DEU`) sert de clé partout, y compris pour la carte
choroplèthe (`locationmode="ISO-3"`). L'agrégat « Monde » est renommé `WLD`
(code onusien `OWID_WRL` dans les fichiers sources) et marqué
`is_aggregate=True` : la page d'accueil l'utilise, le sélecteur de pays et la
carte l'excluent.

## Le bilinguisme

L'interface est en français par défaut, avec un sélecteur dans la barre
latérale pour passer à l'anglais. Les libellés vivent dans `src/i18n.py`
(`TRANSLATIONS`), y compris ceux des graphiques : légendes, axes, infobulles,
barre de couleur. `t("clé")` lit la langue dans `st.session_state`. Les noms de
pays viennent des colonnes `name_fr` / `name_en` du référentiel, et les nombres
suivent la langue : espace fine en français, virgule décimale en anglais.

Un piège Streamlit mérite d'être connu : un widget est identifié par ses
paramètres, étiquette comprise. Changer la langue détruit donc son état. Les
widgets à choix (pays, mesure, sélection du comparateur) utilisent des
**valeurs stables** (codes ISO3, codes `rate`/`absolute`) affichées via
`format_func`, une clé suffixée par la langue et amorcée depuis une variable
stable de `session_state`, purgée dans `app.py` quand on change de langue. Le
curseur d'année, lui, garde une clé fixe : ses options sont des nombres.

## Le comparateur multi-pays

La page « Comparer » superpose jusqu'à huit territoires sur un même graphique,
en solde absolu ou en taux. Chaque territoire garde sa couleur (palette fixe de
huit teintes) et sa propre trace : trait plein pour les estimations,
pointillés pour les projections. Un tableau reprend, pour chaque territoire
sélectionné, les dernières valeurs et l'année de bascule éventuelle.

## Les modules

| Module | Rôle |
| --- | --- |
| `app.py` | Navigation, logo, sélecteur de langue, liens sociaux, version |
| `views/home.py` | KPI mondiaux, série Monde 1950-2100, extrêmes, méthodologie |
| `views/world_map.py` | Choroplèthe + classements, mesure taux (‰) ou effectif |
| `views/country.py` | Historique d'un territoire, bascule réelle ou projetée, export CSV |
| `views/compare.py` | Comparateur multi-pays : courbes superposées et tableau récapitulatif |
| `src/config.py` | Palette, chemins, URLs des sources |
| `src/data.py` | Chargement (cache Streamlit) + logique métier pure (bascules, formatage) |
| `src/i18n.py` | Dictionnaire FR/EN, noms de pays, régions, formatage des nombres |
| `src/charts.py` | Constructeurs Plotly : courbes, projections pointillées, comparaison, choroplèthe |
| `scripts/fetch_data.py` | ETL : téléchargement avec retries, fusion, validation, écriture CSV |
| `VERSION` | Numéro de version, incrémenté par la CI |

## Le pipeline de données, étape par étape

1. **Téléchargement** des deux CSV OWID, avec trois tentatives et une
   temporisation exponentielle ; l'échec est terminal.
2. **Référentiel pays** via `GET /v2/{fr,en}/country` (Banque mondiale,
   paginé), complété par `EXTRA_TERRITORIES`, puis ajout du Monde.
3. **Fusion** des naissances/décès estimés et projetés, idem pour la
   population ; calcul du solde et du taux pour 1 000 habitants ; jointure
   intérieure au référentiel, ce qui écarte les agrégats régionaux d'OWID.
4. **Validation** : au moins 200 pays, présence de `FRA` et `WLD`, 150 années
   ou plus par pays, `naissances − décès = solde`, ordres de grandeur du monde
   en 2023. Un seul contrôle en échec arrête le script avant l'écriture.
5. **Écriture** de `countries.csv`, `natural_balance.csv` (entiers nullables)
   et `_meta.json` (horodatage, bornes, comptages).

## Calendrier des sources

| Source | Publication | Conséquence |
| --- | --- | --- |
| ONU WPP 2024 | Révision 2026 repoussée à 2027 ; l'extraction OWID signale sa prochaine mise à jour pour juillet 2027 | Deux passages par an suffisent |
| Banque mondiale (libellés) | Stable | Sans objet |

## Style visuel

Palette propre à l'application : indigo `#4F46E5` pour l'interface, teal
`#0E9384` pour les naissances et les excédents, ardoise `#3F4756` pour les
décès, corail `#D64550` pour les déficits. La police est celle du système
(pile `system-ui` / Segoe UI / Roboto), sans téléchargement externe. Le thème
(couleurs, polices, rayons, espacements) est déclaré dans
`.streamlit/config.toml` ; le seul CSS restant fixe la largeur de lecture du
contenu. La carte utilise une échelle divergente symétrique autour de zéro
(corail = déficit, blanc = neutre, teal = excédent), et les nombres sont
formatés côté Python pour ne pas dépendre de la locale du navigateur.

## Tests

La suite tourne sans réseau, sur les CSV du dépôt :

- `tests/test_data.py` : bascules durables et ponctuelles, formatage FR/EN,
  bornes « propres » des échelles ;
- `tests/test_i18n.py` : parité des clés FR/EN, paramètres des gabarits,
  régions toutes traduites, formatage des nombres par langue ;
- `tests/test_etl.py` : fusion estimations/projections, taux, agrégat Monde,
  référentiel pays (source Banque mondiale simulée) ;
- `tests/test_charts.py` : traces attendues, pointillés des projections,
  échelles symétriques de la carte, comparateur multi-pays ;
- `tests/test_app.py` : chaque script Streamlit exécuté via `AppTest`,
  interactions (pays, mesure, année de projection, comparateur), affichage de
  la version et des liens sociaux, pages en anglais et **persistance des
  sélections à travers le changement de langue**.

## Version automatique

Le workflow CI contient un job `release` qui, après des tests verts sur un push
`main`, incrémente `VERSION` (x.y.z+1), committe le fichier avec le marqueur
`[skip ci]` (sinon la boucle serait infinie), pose le tag `vX.Y.Z` et publie une
release GitHub via `gh`. L'application lit ce fichier pour afficher sa version
dans la barre latérale.

## Pistes d'extension

- **Autres scénarios** : les variantes haute et basse fécondité existent dans
  le portail de données de l'ONU, mais pas dans les extractions OWID utilisées
  ici. Il faudrait brancher l'ETL sur les fichiers ONU correspondants (ou leur
  API) et ajouter un sélecteur de scénario à l'interface.
- **Comparaison des révisions** : conserver la révision précédente à chaque
  actualisation pour visualiser les corrections apportées par l'ONU.
