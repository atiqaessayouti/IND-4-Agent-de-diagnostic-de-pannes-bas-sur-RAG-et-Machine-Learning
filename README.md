# IND-4 — Détection d'anomalies HDFS avec documentation technique
# Réalisé par : TIMOURTI SANA, ESSAYOUTI ATIQA et MISBAH KAOUTAR

## 1. Présentation du projet

Ce projet compare trois approches de détection d'anomalies sur les mêmes blocs du jeu de données **HDFS_v1** :

1. **TF-IDF + régression logistique** : approche classique de classification supervisée.
2. **LLM avec RAG** : modèle de langage local enrichi par des passages issus d'une documentation technique HDFS.
3. **LLM sans RAG** : même modèle de langage, sans recherche documentaire.

Les trois approches sont évaluées sur les mêmes incidents et selon le même protocole expérimental.

La vérité terrain publique fournit deux classes au niveau du bloc : **Normal** et **Anomaly**. Elle permet donc d'évaluer la classification et d'examiner la qualité des explications produites. Elle ne permet pas, à elle seule, de mesurer l'identification certaine des causes racines ni l'apport de capteurs externes.

## 2. Environnement requis

- Windows 10 ou 11
- Python 3.11
- Ollama pour l'exécution du modèle local
- Espace disque suffisant pour l'archive et les dépendances

Vérifier la version de Python :

```powershell
python --version
```

Installer les dépendances depuis la racine du projet :

```powershell
python -m pip install -r requirements.txt
```

Si l'environnement virtuel existant est associé à une installation Python inaccessible, créer un nouvel environnement sans supprimer l'ancien :

```powershell
py -3.11 -m venv .venv-ind4
.\.venv-ind4\Scripts\python.exe -m pip install -r requirements.txt
```

Dans ce cas, utiliser ensuite `.\.venv-ind4\Scripts\python.exe` à la place de `python` dans les commandes.

## 3. Installation du modèle local

Installer et démarrer [Ollama](https://ollama.com/download/windows), puis télécharger le modèle utilisé dans les expériences :

```powershell
ollama pull qwen2.5:3b-instruct
```

Le modèle est exécuté localement. Le coût direct des appels à une API externe est donc nul dans cette configuration. Ce chiffre n'inclut pas les coûts matériels, l'électricité ou le temps d'exécution.

## 4. Exécution de l'expérience principale

Pour lancer l'expérience complète depuis les données publiques :

```powershell
python -m src.experiment --download
```

Cette commande télécharge, si nécessaire, l'archive [HDFS_v1.zip sur Zenodo](https://zenodo.org/records/8196385), vérifie son empreinte MD5 publiée, lit les fichiers nécessaires et exécute les trois méthodes.

L'archive pèse environ 187 Mo. Il est également possible de fournir directement les fichiers :

```powershell
python -m src.experiment --archive chemin\HDFS_v1.zip
```

ou :

```powershell
python -m src.experiment --logs chemin\HDFS.log --labels chemin\anomaly_label.csv
```

Le fichier `HDFS_2k.log` constitue uniquement un extrait de démonstration. Il ne remplace pas l'archive complète ni les labels au niveau des blocs.

### Configuration de l'expérience finale

L'expérience finale du projet a déjà été exécutée avec la configuration figée et le modèle `qwen2.5:3b-instruct`.

La commande utilisée était :

```powershell
python -m src.experiment --model qwen2.5:3b-instruct --output results/final
```

Cette exécution comprend trois graines expérimentales et 100 blocs de test par graine, soit :

- 300 prédictions avec le classifieur TF-IDF ;
- 600 générations locales avec les deux configurations LLM ;
- 900 prédictions au total.

**Important :** les résultats finaux sont déjà disponibles dans `results/final`. Il ne faut pas relancer cette expérience pour obtenir de nouveaux résultats ou modifier le modèle ou le prompt après coup. Une nouvelle exécution pourrait remplacer ou modifier les résultats existants.

Si une exécution est interrompue avant sa fin, utiliser l'option `--resume` conformément aux paramètres de sortie de cette exécution.

## 5. Vérifications préliminaires

Pour vérifier la chaîne de traitement du classifieur seul, sans Ollama et sans utiliser le test final :

```powershell
python -m src.experiment --download --preview --baseline-only
```

Pour tester les deux approches LLM sur le jeu de prévisualisation, utiliser `--preview` sans `--baseline-only` et choisir un répertoire de sortie distinct :

```powershell
python -m src.experiment --download --preview --output results/preview_agents
```

Ces essais préliminaires ne doivent pas être confondus avec les résultats de l'expérience finale.

## 6. Organisation et exploitation des résultats

Les principaux fichiers générés dans `results/final` sont :

| Fichier | Description |
|---|---|
| `run.json` | Versions, paramètres, matériel déclaré et empreintes des fichiers et du modèle. |
| `splits.json` | Identifiants des blocs utilisés pour l'entraînement, la validation et le test. |
| `summary.json` | Métriques par graine, moyennes, écarts-types, matrices de confusion et comparaisons appariées avec intervalles bootstrap. |
| `predictions.jsonl` | Prédictions, explications, latences, jetons, passages récupérés et références, incident par incident. |
| `annotations.jsonl` | Annotations et état des vérifications manuelles. |
| `review_template.jsonl` | Structure de référence pour les annotations manuelles. |
| `review_summary_20261214.json` | État de la revue manuelle à la date du 14 décembre 2026. |

Les résultats doivent être interprétés en tenant compte des limites du jeu de données, du nombre de graines et du caractère local de l'exécution du modèle.

### État de la revue manuelle

La revue manuelle des explications et des citations a été commencée, mais elle n'est pas entièrement terminée.

À la dernière sauvegarde :

- Vérifications de hallucination : 85 réalisées, 88 en attente.
- Vérifications du support documentaire : 45 réalisées, 44 en attente.

Les réponses incertaines ou non vérifiées ne doivent pas être considérées comme des validations. Les résultats de cette revue doivent donc être présentés comme partiels et ne doivent pas être interprétés comme une vérification exhaustive de toutes les explications.

## 7. Tests

Les tests automatisés ont été exécutés avec :

```powershell
python -m pytest -q
```

Dernier résultat enregistré :

```text
42 passed
```

Ces tests vérifient les composants couverts par la suite de tests du projet. Ils ne remplacent pas l'évaluation expérimentale sur le jeu de test final.

## 8. Documentation complémentaire

Les documents suivants détaillent les choix scientifiques et techniques :

- `docs/protocole.md` : protocole expérimental, méthodes, métriques et revue manuelle.
- `docs/etat_de_l_art.md` : bibliographie et état de l'art.
- `docs/remise.md` : organisation des livrables et étapes de remise.

Les premières démonstrations réalisées avec `python -m src.baseline.train` et `python -m src.baseline.evaluate` sont des essais synthétiques. Elles ne doivent pas être présentées comme les résultats scientifiques de l'expérience finale.

## 9. Limites et précautions d'interprétation

- La vérité terrain concerne la classe du bloc (`Normal` ou `Anomaly`) et non une cause racine certifiée.
- Les performances mesurées dépendent du jeu de données et de la configuration expérimentale utilisée.
- La revue manuelle des hallucinations et du support documentaire est partielle.
- Le coût direct des appels API est nul pour l'exécution locale, sans prise en compte des ressources matérielles et énergétiques.
- Les résultats des trois méthodes doivent être comparés à partir des mêmes blocs et du protocole fixé.

**Pour reproduire les résultats finaux, conserver le modèle, les paramètres, les graines et les fichiers de données utilisés lors de l'expérience initiale.**
