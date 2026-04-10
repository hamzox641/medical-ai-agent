# LLM Service - Medical Report Generation & Chatbot

App Django pour génération de rapports médicaux avec LLM (Claude) et chatbot conversationnel.

## Structure

```
llm_service/
├── services/
│   ├── llm_client.py              # Client API unifié (Claude/GPT)
│   ├── context_builder.py         # Construction contexte médical
│   ├── medical_agent.py           # Orchestrateur Vision→RAG→LLM
│   ├── report_chatbot.py          # Chatbot conversationnel
│   └── conversation_manager.py    # Gestion historique conversations
├── prompts/
│   ├── system_prompt.txt          # Prompt expert radiologist
│   ├── chatbot_system_prompt.txt  # Prompt assistant conversationnel
│   └── safety_guidelines.txt      # Disclaimers légaux
└── utils/
    └── validators.py              # Validation rapports
```

## Configuration

### 1. Variables d'environnement

Ajouter dans `.env` à la racine du projet:

```bash
ANTHROPIC_API_KEY=sk-ant-api03-VOTRE_CLE
```

### 2. Settings.py

L'app est déjà configurée dans `INSTALLED_APPS` et les clés API sont chargées depuis les variables d'environnement.

### 3. Dépendances

Ajouter dans `requirements.txt`:

```
anthropic==0.21.0
python-dotenv==1.0.0
```

## Utilisation

### Génération de rapport médical

```python
from apps.llm_service.services.medical_agent import MedicalAgent

# Initialiser l'agent
agent = MedicalAgent(llm_provider="claude")

# Analyser un DICOM et générer le rapport
result = agent.analyze_dicom("path/to/patient.dcm")

# Accéder aux résultats
print(result['medical_report'])  # Rapport généré
print(result['recommendations'])  # Liste de recommandations
print(result['urgency'])  # "URGENT", "ROUTINE", ou "NON-URGENT"
print(result['vision_analysis'])  # Résultats Vision AI
print(result['rag_context'])  # Contexte RAG
```

### Chatbot conversationnel

```python
from apps.llm_service.services.report_chatbot import ReportChatbot

# Initialiser le chatbot
chatbot = ReportChatbot(llm_provider="claude")

# Obtenir le rapport (depuis MedicalAgent)
result = agent.analyze_dicom("path/to/patient.dcm")

# Poser une question
response = chatbot.chat(
    user_message="Why is the risk level HIGH?",
    report_context=result,
    conversation_history=[]  # Optionnel: historique précédent
)

print(response)
```

### Gestion de conversation

```python
from apps.llm_service.services.conversation_manager import ConversationManager

manager = ConversationManager()

# Ajouter des messages
manager.add_message("session_123", "user", "What does this mean?")
manager.add_message("session_123", "assistant", "Based on the report...")

# Récupérer l'historique
history = manager.get_history("session_123")

# Nettoyer l'historique
manager.clear_history("session_123")
```

## Commande de test

```bash
python manage.py test_llm_agent
```

Cette commande:
1. Génère un rapport médical pour `patient001.dcm`
2. Teste le chatbot avec 3 questions d'exemple
3. Affiche les résultats dans la console

## Pipeline complet

Le `MedicalAgent` orchestre le pipeline suivant:

1. **Vision AI Analysis** → Analyse DICOM avec HybridVisionSystem
2. **RAG Retrieval** → Récupération de guidelines cliniques pertinents
3. **Context Building** → Assemblage du contexte médical optimisé
4. **LLM Generation** → Génération du rapport avec Claude
5. **Validation** → Validation du rapport (sections requises, phrases interdites)
6. **Parsing** → Extraction des recommandations et détermination de l'urgence

## Validation des rapports

Les rapports sont automatiquement validés pour:
- ✅ Sections requises présentes (CLINICAL FINDINGS, IMPRESSION, etc.)
- ✅ Pas de phrases interdites ("definitely diagnosed", "100% confident", etc.)
- ✅ Longueur minimale (500 caractères)
- ✅ Au moins 3 points de recommandation
- ✅ Ajout automatique du disclaimer de sécurité

## Sécurité

- Tous les rapports incluent un disclaimer de sécurité
- Validation stricte des phrases interdites
- Aucune recommandation de traitement spécifique
- Avertissements pour termes sensibles (cancer, malignité, etc.)

## Notes

- Le système utilise Claude 3.5 Sonnet par défaut
- Support OpenAI prévu mais non implémenté (stub)
- Les prompts peuvent être personnalisés dans `prompts/`
- Le contexte est optimisé pour respecter les limites de tokens (8000 par défaut)




