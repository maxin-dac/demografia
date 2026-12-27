# 📊 Demografia

> Version anglaise : [README.md](README.md)

**Comprendre le solde naturel du monde, pays par pays.**

Demografia suit le **solde naturel** - naissances moins décès - de 236 pays et territoires, des estimations de 1950 aux projections de 2100.

Interface bilingue 🇫🇷/🇬🇧 · 236 pays et territoires · sources officielles ONU.

<p align="left">
  <img src="https://img.shields.io/badge/Streamlit-1.68%2B-FF4B4B?style=flat&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/pandas-2.x-150458?style=flat&logo=pandas&logoColor=white" alt="pandas" />
  <img src="https://img.shields.io/badge/Plotly-5.x-636AFD?style=flat&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/ONU-WPP_2024-009EDB?style=flat" alt="United Nations WPP 2024" />
  <img src="https://img.shields.io/badge/Banque_mondiale-libell%C3%A9s-00693E?style=flat&logo=database&logoColor=white" alt="World Bank" />
  <img src="https://img.shields.io/badge/Docker-fourni-2496ED?style=flat&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/CI-GitHub_Actions-2088FF?style=flat&logo=githubactions&logoColor=white" alt="CI" />
  <img src="https://img.shields.io/badge/Bilingue-FR_%7C_EN-008080?style=flat&logo=translate&logoColor=white" alt="Bilingue" />
  <img src="https://img.shields.io/badge/Licence-MIT-yellow?style=flat&logo=opensourceinitiative&logoColor=white" alt="Licence MIT" />
</p>

![aperçu](screenshots/aperçu.png)

## Table des matières

- [Le projet](#le-projet)
- [Questions auxquelles répond le projet](#questions-auxquelles-répond-le-projet)
- [Ce que montre l'application](#ce-que-montre-lapplication)
- [Lire les chiffres](#lire-les-chiffres)
- [Démonstration en ligne](#démonstration-en-ligne)
- [Installation locale](#installation-locale)
- [Docker](#docker)
- [Provenance des données](#provenance-des-données)
- [Actualisation des données](#actualisation-des-données)
- [Principes méthodologiques](#principes-méthodologiques)
- [Limites assumées](#limites-assumées)
- [Structure du projet](#structure-du-projet)
- [Documentation et tests](#documentation-et-tests)
- [Auteur](#auteur)
- [Licence](#licence)

## Le projet

La population d'un territoire croît naturellement quand les naissances dépassent les décès, recule dans le cas contraire. Ce basculement, déjà acquis dans une grande partie de l'Europe et de l'Asie de l'Est, s'étend peu à peu à d'autres régions du monde.

Demografia met ces dynamiques à portée de clic : un indicateur, une carte, un pays, et l'on comprend en quelques secondes où la population progresse encore « naturellement » et où elle commence à reculer.

## Questions auxquelles répond le projet

Un territoire gagne-t-il ou perd-il des habitants au seul jeu des naissances et des décès ? Demografia répond à cette question pour 236 pays et territoires, à partir des séries publiées par les Nations unies depuis 1950.

La carte mondiale identifie les territoires dont le solde naturel reste positif, ceux entrés en déclin et l'évolution de cette frontière d'une année à l'autre. La comparaison peut s'effectuer en taux, pour neutraliser les différences de taille, ou en volume, pour mesurer l'ampleur réelle de chaque dynamique. Les classements associés permettent d'en suivre les recompositions au fil des décennies.

La page par pays précise, pour chaque territoire, la date à partir de laquelle les décès dépassent durablement les naissances, distingue les creux passagers d'une véritable inversion de tendance et présente les projections des Nations unies jusqu'en 2100. Le comparateur confronte jusqu'à huit territoires afin d'établir lesquels basculent en premier et à quel rythme.

Le périmètre est également explicite. Le solde naturel ne tient pas compte des migrations : une population peut croître malgré un solde négatif, ou reculer malgré un solde positif. Les valeurs postérieures à 2023 relèvent de projections dépendant d'hypothèses, et non de prévisions. Chaque indicateur est défini dans l'application afin que le lecteur sache précisément ce qu'il consulte.

## Ce que montre l'application

| Page | Contenu |
| --- | --- |
| **Accueil** | Indicateurs clés du monde, courbe naissances/décès de 1950 à 2100, extrêmes de l'année, méthodologie |
| **Carte mondiale** | Choroplèthe interactif (taux pour 1 000 hab. ou effectif absolu), curseur d'année 1950-2100, classements |
| **Par pays** | Historique de chaque territoire, projections en pointillés, détection de l'année de bascule, export CSV |
| **Comparer** | Jusqu'à huit territoires superposés (solde ou taux), tableau des dernières valeurs et des bascules |

## Lire les chiffres

| Repère | Lecture |
| --- | --- |
| **Naissances / décès** | Effectifs annuels d'une population, pour une année civile donnée |
| **Solde naturel** | Naissances moins décès : positif, il fait croître la population ; négatif, il la réduit |
| **Taux naturel (‰)** | Solde ramené à 1 000 habitants, pour comparer des territoires de tailles très différentes |
| **Taux bruts de natalité / mortalité** | Naissances (ou décès) pour 1 000 habitants, sur la même année - page « Par pays » |
| **Estimations / projections** | Séries ONU rétrospectives jusqu'en 2023 ; scénario médian au-delà, tracé en pointillés |
| **Année de bascule** | Année où le solde devient durablement négatif (un creux isolé ne compte pas) |
| **Couleurs de la carte** | Teal : naissances dominantes · corail : décès dominants · blanc : autour de zéro · gris : donnée absente |

## Démonstration en ligne

<a href="https://demografia.streamlit.app" target="_blank"><img src="https://img.shields.io/badge/▶_Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo" /></a> sur Streamlit Community Cloud.

## Installation locale

```bash
git clone https://github.com/maxin-dac/demografia.git
cd demografia
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

L'application est servie sur <http://localhost:8501>.

## Docker

```bash
docker build -t demografia .
docker run --rm -p 8501:8501 demografia
```

## Provenance des données

| Source | Contenu |
| --- | --- |
| [Nations unies - *World Population Prospects 2024*](https://population.un.org/wpp), via les extractions CSV publiques d'[Our World in Data](https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100) | Naissances, décès et population par pays : estimations 1950-2023 et projections 2024-2100 (scénario médian) |
| [Banque mondiale](https://data.worldbank.org) | Libellés des pays en français et en anglais (aucune donnée démographique) |

## Actualisation des données

```bash
python scripts/fetch_data.py
```

Le script télécharge les extractions ONU, recalcule les indicateurs dérivés puis **valide** le résultat (pays couverts, profondeur des séries, cohérence des soldes, ordres de grandeur) : il échoue plutôt que d'écrire des données douteuses.

Le workflow [`Données : actualisation`](.github/workflows/update-data.yml) fait tourner la même commande deux fois par an et committe le résultat.

## Principes méthodologiques

- L'application ne fabrique aucune donnée. Naissances et décès sont les effectifs annuels publiés par l'ONU pour chaque pays et territoire ; le solde est leur différence, et le taux ce même solde ramené à 1 000 habitants. Les agrégats régionaux du fichier source sont écartés, à l'exception du total mondial (code `WLD`), réservé aux indicateurs de l'accueil.
- Le script de préparation fusionne estimations et projections, puis vérifie le résultat avant d'écrire les CSV : nombre de pays couverts, profondeur des séries, cohérence `naissances − décès = solde`, ordres de grandeur du monde en 2023. En cas d'incohérence, il s'arrête sans rien écrire.

## Limites assumées

- Les valeurs postérieures à 2023 sont des **projections**, pas des prévisions : elles dépendent d'hypothèses de fécondité, de mortalité et de migration, et sont clairement signalées dans l'interface (pointillés, mentions). Le scénario affiché est le scénario médian.
- La **révision 2026** des Perspectives de la population mondiale a été repoussée à 2027 par l'ONU : la révision 2024 reste la plus récente.
- Le solde naturel **ne tient pas compte des migrations** : une population peut augmenter malgré un solde négatif (immigration) ou diminuer malgré un solde positif (émigration).
- Les frontières et définitions de territoires varient d'une source à l'autre : les chiffres peuvent donc légèrement différer d'autres sites démographiques.

## Structure du projet

```text
demografia/
├── app.py                  # navigation, identité visuelle, langue, liens sociaux
├── views/                  # pages : accueil, carte mondiale, par pays, comparer
├── src/
│   ├── config.py           # palette, chemins, URLs des sources
│   ├── data.py             # chargement (cache Streamlit) + logique métier
│   ├── charts.py           # graphiques Plotly (courbes, projections, carte)
│   └── i18n.py             # interface bilingue FR/EN, noms de pays, formats
├── scripts/fetch_data.py   # ETL : téléchargement, dérivation, validation
├── data/                   # CSV ONU figés, actualisés par GitHub Actions
├── tests/                  # pytest : métier, i18n, ETL, graphiques, AppTest
├── docs/ARCHITECTURE.md    # décisions et guide d'extension
├── .streamlit/config.toml  # thème : couleurs, police native, espacements
├── Dockerfile              # image de l'application
├── VERSION                 # incrémenté à chaque push sur main
├── README.md / README.fr.md
└── .github/workflows/      # CI (lint, tests, release) et actualisation des données
```

## Documentation et tests

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) - décisions structurantes, modules, ETL en détail.
- `pytest` - suite de tests : logique métier, bilinguisme, ETL, graphiques et pages Streamlit exécutées de bout en bout via `AppTest`, sans réseau.
- `ruff` - lint.

```bash
pip install -r requirements.txt -r requirements-dev.txt
ruff check .
python -m pytest
```

## Auteur

Maxime NDACLEU - Data Analyst & BI

<p align="left">
<a href="https://github.com/maxin-dac"><img src="https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white" alt="GitHub" /></a>
<a href="https://www.linkedin.com/in/maximendacleu"><img src="https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
</p>

## Licence

Code sous licence [MIT](LICENSE). Données : Nations unies (*World Population Prospects*, réutilisation libre avec attribution) et Banque mondiale pour les libellés des pays.
