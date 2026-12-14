# IND-4 — État des livrables

Ce document présente l'état réel du projet IND-4 au 14 décembre 2026.
Il distingue les résultats expérimentaux obtenus, les vérifications réalisées
et les éléments qui restent à finaliser.

## J5 — Résultats, ablation et analyse des erreurs

### Expérience finale

L'expérience comparative a été exécutée avec le modèle local
`qwen2.5:3b-instruct`.

- 3 graines expérimentales.
- 100 incidents de test par graine.
- 3 méthodes comparées.
- 900 prédictions au total :
  - 300 pour TF-IDF + Logistic Regression ;
  - 300 pour LLM avec RAG ;
  - 300 pour LLM sans retrieval.

Les résultats détaillés sont conservés dans `results/final/summary.json`
et les prédictions dans `results/final/predictions.jsonl`.

### Résultats principaux

| Métrique | TF-IDF + LR | LLM + RAG | LLM sans RAG |
|---|---:|---:|---:|
| Accuracy | 0.9733 ± 0.0058 | 0.4933 ± 0.0153 | 0.5233 ± 0.0306 |
| Anomaly F1 | 0.9726 ± 0.0061 | 0.4280 ± 0.0514 | 0.5619 ± 0.0283 |
| Anomaly recall | 0.9467 ± 0.0115 | 0.3467 ± 0.0416 | 0.5533 ± 0.0503 |
| Latence p50 (ms) | 2.33 ± 0.24 | 32109.76 ± 8252.43 | 23405.92 ± 13530.05 |

Les valeurs sont exprimées en moyenne ± écart-type sur les trois graines.

Le baseline TF-IDF obtient les meilleures performances de classification
et la latence la plus faible dans cette expérience. Les deux approches LLM
présentent des performances inférieures. Le RAG apporte une possibilité
de traçabilité par les citations, mais ne démontre pas ici une amélioration
globale de la classification par rapport au LLM sans retrieval.

Le coût direct des appels API est nul, car le modèle est exécuté localement
avec Ollama. Ce chiffre n'inclut pas le coût matériel ni l'électricité.

### Revue manuelle

La revue sémantique des annotations reste partielle au 14 décembre 2026 :

- Hallucinations examinées : 85 ; en attente : 88.
- Soutien des sources examiné : 45 ; en attente : 44.

Ces valeurs décrivent l'avancement de la revue et ne doivent pas être
interprétées comme une validation complète. Les résultats de cette revue
doivent être présentés avec cette limite.

### Tests

La suite de tests a été exécutée avec succès :

`python -m pytest -q`

Résultat : 42 tests passés.

## J6 — Article, documentation et soutenance

### Documents disponibles

Le dossier `docs/` contient notamment :

- `article_ind4.md` : brouillon de l'article scientifique ;
- `etat_de_l_art.md` : état de l'art ;
- `protocole.md` : protocole expérimental ;
- `partie1_dataset_baseline.md` : présentation du dataset et du baseline ;
- `analyse-erreurs-baseline.md` : analyse des erreurs du baseline ;
- `script_soutenance_partie1.md` : notes de préparation de la soutenance ;
- `plot_baseline.py` : script de visualisation du baseline.

Le brouillon de l'article doit être harmonisé avec les résultats finaux
et la limite de la revue manuelle avant sa mise en forme définitive.

### Présentation

La présentation PowerPoint reste à préparer ou à finaliser à partir
des résultats validés, du protocole, des analyses et des limites
de l'expérience.

### Code et reproductibilité

Le dépôt contient le code source, `README.md` et `requirements.txt`.
Les résultats expérimentaux générés sont conservés localement dans
`results/final/`, dossier ignoré par Git. Une archive ZIP de remise
inclut les fichiers essentiels du code et les résultats finaux.

La reproduction de l'expérience est documentée dans le README.
Le modèle Ollama et l'archive de données doivent être disponibles
localement pour relancer l'expérience.

## Limites à signaler

- Le jeu de test utilisé est équilibré entre les classes Normal et Anomaly ;
  il ne représente pas nécessairement la prévalence réelle en production.
- La classification porte sur les incidents/blocs étudiés et ne constitue
  pas une identification certaine de la cause racine.
- La revue manuelle des hallucinations et du soutien des sources est partielle.
- Les performances des modèles LLM dépendent du modèle local et de
  l'environnement d'exécution.

## État général

Le pipeline expérimental, la comparaison des trois méthodes et les tests
automatisés ont été exécutés. Les résultats sont disponibles et documentés.
La revue manuelle reste partielle ; l'article et la présentation doivent
être finalisés avant la remise académique.
