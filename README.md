<!-- Main project documentation for GitHub publication and local setup. -->

# Medical AI Agent

Application full-stack d'analyse de radiographies thoraciques DICOM avec vision par ordinateur, RAG et génération de rapport assistée par LLM.

## Stack

- Backend : Django 4.2 + Django REST Framework
- Frontend : React 18 + Vite
- Vision : TorchXRayVision, MONAI, PyTorch
- RAG : ChromaDB + embeddings HuggingFace/LangChain
- LLM : OpenAI, Anthropic ou Gemini via LangChain

## Fonctionnalités

- Upload et analyse d'images DICOM thoraciques
- Classification de pathologies pulmonaires
- Segmentation et estimation de zones anormales
- Calcul d'un score de risque
- Génération d'un rapport médical structuré
- Chat contextuel sur le rapport généré
- Historique des analyses

## Structure Du Projet

```text
.
├── medical_agent_backend/
│   ├── apps/
│   │   ├── ai_engine/
│   │   ├── api/
│   │   ├── core/
│   │   ├── llm_service/
│   │   └── rag_system/
│   ├── config/
│   ├── sample_images/
│   └── tests/
├── medical-agent-frontend/
├── manage.py
├── requirements.txt
└── README.md
```

## Architecture

Le pipeline suit cet ordre :

1. Upload DICOM via le frontend React.
2. Réception par l'API Django.
3. Lecture et normalisation DICOM.
4. Analyse vision : classification, segmentation, features, score de risque.
5. Recherche de guidelines médicales via RAG.
6. Génération d'un rapport médical structuré via LangChain.
7. Sauvegarde en base et exposition du rapport au frontend.

## Prérequis

- Python 3.10+
- Node.js 18+
- npm

## Installation Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Installation Frontend

```bash
cd medical-agent-frontend
npm install
cd ..
```

## Configuration

Créez un fichier `.env` à la racine du projet.

Exemple minimal :

```bash
DEBUG=True
SECRET_KEY=change-me
LLM_PROVIDER=openai

OPENAI_API_KEY=your-openai-key
# ou
# ANTHROPIC_API_KEY=your-anthropic-key
# ou
# GOOGLE_API_KEY=your-google-key
```

Variables utiles :

- `LLM_PROVIDER=openai|anthropic|gemini`
- `OPENAI_MODEL`
- `ANTHROPIC_MODEL`
- `GEMINI_MODEL`
- `LLM_TEMPERATURE`
- `LLM_MAX_TOKENS`
- `RAG_DATA_DIR`
- `RAG_EMBEDDINGS_DIR`

## Démarrage

Backend :

```bash
python3 manage.py migrate
python3 manage.py runserver
```

Frontend :

```bash
cd medical-agent-frontend
npm run dev
```

Application :

- Backend : `http://localhost:8000`
- Frontend : `http://localhost:5173`

## Régénérer Les Embeddings ChromaDB

Pour reconstruire l'index RAG depuis zéro :

```bash
python3 manage.py shell -c "from apps.rag_system.ingestion import GuidelineIngestion; print(GuidelineIngestion().rebuild())"
```

## Ce Qui Doit Être Versionné

À pousser sur GitHub :

- le code source backend et frontend
- `requirements.txt`
- `manage.py`
- `.gitignore`
- `README.md`
- éventuellement `sample_images/` si vous voulez fournir des exemples

À ne pas pousser :

- `.env`
- `db.sqlite3`
- `media/`
- `logs/`
- `staticfiles/`
- `node_modules/`
- `__pycache__/`

## État De La Refactorisation

La couche IA a été réorganisée pour séparer :

- `ai_engine/dicom`
- `ai_engine/vision`
- `ai_engine/pipeline`
- `llm_service/providers`
- `llm_service/chains`
- `llm_service/schemas`
- `rag_system/retriever`, `vector_store`, `ingestion`

Des wrappers de compatibilité restent présents pour ne pas casser l'API existante pendant la transition.

## Remarques

- La base de données par défaut en développement est SQLite.
- Les dossiers `media`, `logs` et `staticfiles` sont générés localement.
- Les clés API LLM sont nécessaires pour la génération de rapport et le chatbot.
