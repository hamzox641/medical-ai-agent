"""
Script pour télécharger automatiquement des guidelines médicaux
et générer des fichiers texte dans le projet Django medical_agent_backend.

Usage:
    python medical_agent_backend/apps/rag_system/tools/download_guidelines.py
    (depuis la racine du projet où se trouve manage.py)
"""

import requests
import time
from pathlib import Path
from typing import Dict, Tuple

# Calcul du chemin de base (racine du projet où se trouve manage.py)
# Le script est dans: medical_agent_backend/apps/rag_system/tools/
# On essaie d'abord parents[4] (racine workspace), puis parents[3] (medical_agent_backend)
script_path = Path(__file__).resolve()
base_candidate_1 = script_path.parents[4]  # Racine workspace
base_candidate_2 = script_path.parents[3]  # medical_agent_backend

# Vérifier quel chemin contient manage.py
if (base_candidate_1 / "manage.py").exists():
    BASE_DIR = base_candidate_1
    GUIDELINES_DIR = BASE_DIR / "medical_agent_backend" / "apps" / "rag_system" / "data" / "medical_guidelines"
elif (base_candidate_2 / "manage.py").exists():
    BASE_DIR = base_candidate_2
    GUIDELINES_DIR = BASE_DIR / "apps" / "rag_system" / "data" / "medical_guidelines"
else:
    # Fallback: utiliser parents[4] par défaut
    BASE_DIR = base_candidate_1
    GUIDELINES_DIR = BASE_DIR / "medical_agent_backend" / "apps" / "rag_system" / "data" / "medical_guidelines"

# URLs des documents PDF à télécharger
DOCUMENTS_URLS = {
    "who_tuberculosis_2023.pdf": {
        "url": "https://iris.who.int/bitstream/handle/10665/376324/9789240083851-eng.pdf",
        "description": "WHO Tuberculosis Guidelines 2023"
    },
    "cdc_pneumonia_factsheet.pdf": {
        "url": "https://www.cdc.gov/pneumonia/downloads/pneumonia-factsheet.pdf",
        "description": "CDC Pneumonia Factsheet"
    },
}

# Contenu des fichiers texte à créer
TEXT_DOCUMENTS = {
    "pneumonia_guidelines.txt": """
GUIDELINES CLINIQUES - PNEUMONIE

1. DÉFINITION ET CLASSIFICATION

La pneumonie est une infection aiguë du parenchyme pulmonaire causée par des micro-organismes.
Classification selon le contexte d'acquisition :
- Pneumonie communautaire (PAC)
- Pneumonie nosocomiale (PNA)
- Pneumonie associée aux soins de santé (PASS)

2. DIAGNOSTIC CLINIQUE

Symptômes typiques :
- Fièvre > 38°C ou hypothermie < 36°C
- Toux productive ou sèche
- Dyspnée, polypnée
- Douleur thoracique pleurale
- Signes d'auscultation : râles crépitants, matité, souffle tubaire

Examens complémentaires :
- Radiographie thoracique : opacité alvéolaire ou interstitielle
- Numération formule sanguine : leucocytose > 12 000/mm³ ou < 4 000/mm³
- CRP > 50 mg/L (suggère une origine bactérienne)
- Hémocultures (si hospitalisation)
- Examen cytobactériologique des crachats (ECBC)

3. ÉVALUATION DE LA GRAVITÉ

Score de CURB-65 (Community-acquired pneumonia) :
- Confusion (C)
- Urée > 7 mmol/L (U)
- Fréquence respiratoire ≥ 30/min (R)
- Pression artérielle systolique < 90 mmHg ou diastolique ≤ 60 mmHg (B)
- Âge ≥ 65 ans (65)

Interprétation :
- Score 0-1 : traitement ambulatoire
- Score 2 : hospitalisation à envisager
- Score ≥ 3 : hospitalisation ou soins intensifs

Score de Fine (PSI - Pneumonia Severity Index) :
- Évaluation plus complexe avec 20 variables
- Classes I-V selon le risque de mortalité

4. TRAITEMENT ANTIBIOTIQUE

Pneumonie communautaire (ambulatoire) :
- Amoxicilline 1g x 3/jour (7 jours) OU
- Amoxicilline-acide clavulanique 1g x 3/jour
- Alternative : Lévofloxacine 500-750 mg/jour si allergie aux bêta-lactamines

Pneumonie communautaire (hospitalisation) :
- Amoxicilline-acide clavulanique IV + Macrolide (azithromycine)
- Alternative : Céphalosporine de 3e génération (ceftriaxone) + Macrolide

Pneumonie nosocomiale :
- Antibiothérapie probabiliste large spectre selon les facteurs de risque
- Ajustement selon l'antibiogramme après 48-72h

5. PRÉVENTION

- Vaccination anti-pneumococcique (Prevenar 13, Pneumovax 23)
- Vaccination anti-grippale annuelle
- Mesures d'hygiène (lavage des mains)
- Arrêt du tabac

6. SUIVI ET CRITÈRES D'AMÉLIORATION

Amélioration attendue sous traitement :
- Diminution de la fièvre en 48-72h
- Amélioration clinique en 3-5 jours
- Résolution radiologique en 4-6 semaines (plus lent chez les personnes âgées)

Indicateurs d'échec thérapeutique :
- Aggravation clinique après 72h
- Persistance de la fièvre
- Apparition de complications (empyème, abcès)

7. COMPLICATIONS

- Épanchement pleural parapneumonique
- Empyème
- Abcès pulmonaire
- Syndrome de détresse respiratoire aiguë (SDRA)
- Septicémie
- Insuffisance respiratoire aiguë
""",

    "lung_nodules_guidelines.txt": """
GUIDELINES CLINIQUES - NODULES PULMONAIRES

1. DÉFINITION

Nodule pulmonaire : opacité ronde ou ovale, bien délimitée, de diamètre ≤ 3 cm,
entourée de parenchyme pulmonaire aéré.

Classification par taille :
- Micronodule : < 3 mm
- Petit nodule : 3-6 mm
- Nodule : 6-30 mm
- Masse : > 30 mm

2. GUIDELINES FLEISCHNER SOCIETY (2017)

NODULES SOLIDES

Nodule solide < 6 mm :
- Nodule unique : pas de suivi nécessaire (faible risque)
- Nodules multiples : suivi à 12 mois si ≥ 6 mm

Nodule solide 6-8 mm :
- Nodule unique : scanner à 6-12 mois, puis à 18-24 mois si stable
- Nodules multiples : scanner à 3-6 mois, puis à 18-24 mois

Nodule solide > 8 mm :
- Évaluation du risque (modèles prédictifs : Mayo Clinic, Brock)
- Scanner à 3 mois, puis selon l'évolution
- Considérer TEP-FDG ou biopsie selon la probabilité de malignité

NODULES EN VERRE DÉPOLI (GGO - Ground Glass Opacity)

Nodule en verre dépoli < 6 mm :
- Pas de suivi nécessaire

Nodule en verre dépoli ≥ 6 mm :
- Scanner à 6-12 mois, puis tous les 2 ans pendant 5 ans

NODULES PARTIELLEMENT SOLIDES

Nodule partiellement solide < 6 mm :
- Pas de suivi nécessaire

Nodule partiellement solide ≥ 6 mm :
- Scanner à 3-6 mois pour évaluer la composante solide
- Si stable, suivi annuel pendant 5 ans

3. LUNG-RADS (Lung CT Screening Reporting and Data System)

Classification pour le dépistage du cancer du poumon par scanner basse dose :

- Catégorie 0 : Évaluation incomplète, scanner de référence nécessaire
- Catégorie 1 : Négatif, pas de nodule ou nodule bénin
- Catégorie 2 : Nodule bénin ou comportement bénin, suivi annuel
- Catégorie 3 : Nodule probablement bénin, suivi à 6 mois
- Catégorie 4A : Nodule suspect, suivi à 3 mois ou TEP-FDG
- Catégorie 4B : Nodule très suspect, suivi à 1 mois ou TEP-FDG
- Catégorie 4X : Nodule avec caractéristiques supplémentaires de malignité
- Catégorie 5 : Nodule très suspect de cancer, prise en charge appropriée

4. FACTEURS DE RISQUE DE MALIGNITÉ

Facteurs favorisant la malignité :
- Taille > 8 mm
- Augmentation de taille au suivi
- Marges spiculées ou irrégulières
- Localisation supérieure
- Antécédents de tabagisme
- Antécédents personnels ou familiaux de cancer
- Exposition à l'amiante, radon
- Composante solide dans un nodule partiellement solide

Facteurs favorisant la bénignité :
- Calcifications (pop-corn, centrales, diffuses)
- Taille < 6 mm
- Stabilité sur 2 ans
- Forme ronde, marges lisses
- Densité de graisse (hamartome)

5. MODALITÉS D'IMAGERIE

Scanner thoracique :
- Technique : coupes fines (1-1.25 mm), reconstruction MIP
- Injection de contraste : utile pour caractérisation si nodule > 8 mm
- Scanner basse dose : pour le dépistage (réduction de 50-75% de la dose)

TEP-FDG (Tomographie par Émission de Positons) :
- Indication : nodules > 8 mm, probabilité intermédiaire de malignité
- SUVmax > 2.5 : suspect de malignité
- Limites : faux négatifs (carcinome in situ, adénocarcinome lépidique), faux positifs (inflammation)

IRM : rôle limité, principalement pour caractérisation tissulaire

6. PRISE EN CHARGE SELON LA PROBABILITÉ

Probabilité faible (< 5%) :
- Suivi selon Fleischner
- Pas d'intervention immédiate

Probabilité intermédiaire (5-65%) :
- TEP-FDG si nodule > 8 mm
- Biopsie guidée par scanner si TEP positive
- Suivi rapproché si TEP négative mais suspicion clinique

Probabilité élevée (> 65%) :
- Biopsie ou résection chirurgicale
- Évaluation multidisciplinaire (oncologie, chirurgie thoracique)

7. TECHNIQUES DE BIOPSIE

Biopsie transbronchique :
- Navigation électromagnétique (ENB)
- Échographie endobronchique (EBUS)
- Indication : nodules centraux ou périphériques accessibles

Biopsie percutanée guidée par scanner :
- Indication : nodules périphériques
- Complications : pneumothorax (15-30%), hémoptysie (5-10%)

Chirurgie :
- Résection cunéiforme ou segmentaire (VATS - Video-Assisted Thoracoscopic Surgery)
- Lobectomie si diagnostic de cancer confirmé

8. SUIVI ET SURVEILLANCE

Durée du suivi :
- Minimum 2 ans pour établir la stabilité
- Suivi prolongé pour nodules en verre dépoli (jusqu'à 5 ans)

Critères d'arrêt du suivi :
- Résolution complète du nodule
- Stabilité sur 2 ans minimum
- Diagnostic de bénignité confirmé (calcifications, graisse)

9. DÉPISTAGE ORGANISÉ

Critères d'éligibilité (USPSTF, 2021) :
- Âge 50-80 ans
- Antécédents de tabagisme ≥ 20 paquets-années
- Tabagisme actif ou arrêté depuis < 15 ans
- Scanner basse dose annuel

Bénéfices vs risques :
- Réduction de la mortalité par cancer du poumon de 20-25%
- Taux de faux positifs : 10-15%
- Surdiagnostic estimé à 10-20%
""",

    "copd_guidelines.txt": """
GUIDELINES CLINIQUES - BPCO (BRONCHOPNEUMOPATHIE CHRONIQUE OBSTRUCTIVE)

1. DÉFINITION GOLD 2024

La BPCO est une maladie respiratoire chronique caractérisée par :
- Symptômes respiratoires persistants (dyspnée, toux, expectoration)
- Limitation du débit aérien (rapport VEMS/CVF < 0.70 après bronchodilatateur)
- Exposition à des particules ou gaz nocifs (principalement tabac)

2. FACTEURS DE RISQUE

Facteurs principaux :
- Tabagisme (80-90% des cas)
- Exposition professionnelle (poussières, fumées, vapeurs)
- Pollution atmosphérique (intérieur et extérieur)
- Infections respiratoires dans l'enfance
- Déficit en alpha-1-antitrypsine (rare, 1-2%)

Facteurs de risque génétiques :
- Déficit en alpha-1-antitrypsine
- Polymorphismes génétiques (GST, EPHX1)

3. DIAGNOSTIC

Symptômes :
- Dyspnée d'effort progressive
- Toux chronique productive
- Sibilances
- Fatigue, perte de poids (stades avancés)

Examen physique :
- Distension thoracique
- Expiration prolongée
- Râles sibilants
- Signes d'insuffisance cardiaque droite (stades avancés)

Examens complémentaires :
- Spirométrie : VEMS/CVF < 0.70 après bronchodilatateur (critère diagnostique)
- Radiographie thoracique : hyperinflation, emphysème
- Scanner thoracique : évaluation de l'emphysème, exclusion d'autres pathologies
- Gaz du sang : évaluation de l'insuffisance respiratoire
- Alpha-1-antitrypsine : si début précoce ou antécédents familiaux

4. CLASSIFICATION GOLD (2024)

Évaluation combinée selon :
A) Symptômes (mMRC ou CAT)
B) Risque d'exacerbations
C) Comorbidités

CAT (COPD Assessment Test) :
- Score 0-40
- ≥ 10 : symptômes significatifs

mMRC (modified Medical Research Council) :
- Grade 0 : dyspnée uniquement à l'effort intense
- Grade 1 : dyspnée en montant une côte ou en marchant rapidement
- Grade 2 : dyspnée en marchant à son rythme sur terrain plat
- Grade 3 : arrêt pour reprendre son souffle après 100 m
- Grade 4 : dyspnée au repos

Classification GOLD par stades :
- GOLD 1 (léger) : VEMS ≥ 80% théorique
- GOLD 2 (modéré) : VEMS 50-79% théorique
- GOLD 3 (sévère) : VEMS 30-49% théorique
- GOLD 4 (très sévère) : VEMS < 30% théorique

Groupes GOLD (A, B, E) :
- Groupe A : peu de symptômes, faible risque d'exacerbations
- Groupe B : symptômes importants, faible risque d'exacerbations
- Groupe E : risque élevé d'exacerbations (indépendamment des symptômes)

5. TRAITEMENT PHARMACOLOGIQUE

BRONCHODILATATEURS

Bêta-2-agonistes de courte durée d'action (SABA) :
- Salbutamol, Terbutaline
- Utilisation à la demande pour symptômes aigus

Bêta-2-agonistes de longue durée d'action (LABA) :
- Formotérol, Salmétérol, Indacatérol, Olodatérol
- Durée d'action : 12-24h

Anticholinergiques de courte durée (SAMA) :
- Ipratropium

Anticholinergiques de longue durée (LAMA) :
- Tiotropium, Glycopyrronium, Umeclidinium, Aclidinium
- Durée d'action : 12-24h

Association LABA/LAMA :
- Indacatérol/Glycopyrronium
- Vilanterol/Umeclidinium
- Formotérol/Aclidinium
- Efficacité supérieure aux monothérapies

CORTICOÏDES INHALÉS (ICS)

Indications :
- Groupe E avec exacerbations fréquentes
- Association avec asthme (asthme-BPCO overlap)
- Éosinophilie sanguine ≥ 300/μL

Associations fixes :
- LABA/ICS : Salmétérol/Fluticasone, Formotérol/Budésonide
- LABA/LAMA/ICS : Triféka (triple thérapie)

ROFUMILAST

Inhibiteur de la phosphodiestérase-4 :
- Indication : BPCO sévère avec exacerbations fréquentes malgré traitement optimal
- Réduction des exacerbations de 15-20%

THÉOPHYLLINE

Utilisation limitée :
- Effets secondaires fréquents
- Interactions médicamenteuses nombreuses
- Réservé aux cas réfractaires

6. STRATÉGIE THÉRAPEUTIQUE SELON GOLD

Groupe A :
- Bronchodilatateur de courte durée (SABA ou SAMA) à la demande
- Si symptômes persistants : LAMA ou LABA en continu

Groupe B :
- LAMA ou LABA en traitement de fond
- Si dyspnée persistante : association LABA/LAMA

Groupe E :
- LABA/LAMA en première intention
- Si exacerbations persistantes : ajouter ICS (triple thérapie)
- Si éosinophilie ≥ 300/μL : privilégier ICS plus tôt

7. TRAITEMENT NON PHARMACOLOGIQUE

ARRÊT DU TABAC :
- Intervention la plus importante
- Counseling, substituts nicotiniques, varénicline, bupropion
- Réduction du déclin du VEMS

RÉADAPTATION RESPIRATOIRE :
- Exercices d'endurance (marche, vélo)
- Renforcement musculaire
- Éducation thérapeutique
- Amélioration de la qualité de vie et de la tolérance à l'effort

OXYGÉNOTHÉRAPIE :
- Indication : PaO2 < 55 mmHg ou < 60 mmHg avec complications
- Durée : ≥ 15h/jour
- Objectif : PaO2 ≥ 60 mmHg, SaO2 ≥ 90%

VENTILATION NON INVASIVE (VNI) :
- Indication : Insuffisance respiratoire chronique hypercapnique
- Amélioration de la survie, réduction des hospitalisations

CHIRURGIE :
- Réduction de volume pulmonaire (LVRS) : emphysème hétérogène
- Transplantation pulmonaire : stade terminal

8. EXACERBATIONS

Définition : aggravation aiguë des symptômes respiratoires au-delà des variations quotidiennes,
nécessitant une modification du traitement.

Causes :
- Infections (virales 50%, bactériennes 30%)
- Pollution atmosphérique
- Non-observance thérapeutique

Traitement :
- Augmentation des bronchodilatateurs
- Corticostéroïdes systémiques (prednisone 30-40 mg/jour, 5-7 jours)
- Antibiotiques si signes d'infection bactérienne (purulence des expectorations)
- Oxygénothérapie si nécessaire
- VNI si insuffisance respiratoire aiguë

Prévention :
- Vaccination anti-grippale annuelle
- Vaccination anti-pneumococcique
- Traitement de fond optimal
- Éducation du patient

9. COMORBIDITÉS FRÉQUENTES

- Maladies cardiovasculaires (30-50%)
- Anxiété et dépression (20-40%)
- Ostéoporose (30-50%)
- Syndrome d'apnées du sommeil (10-15%)
- Cancer du poumon
- Diabète
- Cachexie, sarcopénie

Prise en charge globale nécessaire.

10. SUIVI

Consultations régulières :
- Évaluation des symptômes (CAT, mMRC)
- Évaluation de la fonction respiratoire (spirométrie annuelle)
- Évaluation des exacerbations
- Ajustement thérapeutique
- Dépistage des comorbidités

Objectifs :
- Réduction des symptômes
- Prévention des exacerbations
- Amélioration de la qualité de vie
- Réduction de la mortalité
"""
}


def download_pdf(filename: str, info: Dict[str, str]) -> bool:
    """
    Télécharge un fichier PDF depuis une URL.
    
    Args:
        filename: Nom du fichier à sauvegarder
        info: Dictionnaire contenant 'url' et 'description'
    
    Returns:
        True si le téléchargement a réussi, False sinon
    """
    filepath = GUIDELINES_DIR / filename
    
    # Vérifier si le fichier existe déjà
    if filepath.exists():
        print(f"⏭️  Déjà présent, on skip: {filename}")
        return True
    
    print(f"📥 Téléchargement: {info['description']}...")
    print(f"   URL: {info['url']}")
    
    try:
        response = requests.get(info["url"], timeout=20, stream=True)
        
        if response.status_code == 200:
            # Écrire le fichier en mode binaire
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            file_size = filepath.stat().st_size / (1024 * 1024)  # Taille en Mo
            print(f"   ✅ Téléchargé avec succès: {filename} ({file_size:.2f} Mo)")
            return True
        else:
            print(f"   ❌ Erreur HTTP {response.status_code} pour {filename}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"   ⏱️  Timeout lors du téléchargement de {filename}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Erreur réseau pour {filename}: {str(e)}")
        return False
    except Exception as e:
        print(f"   ❌ Erreur inattendue pour {filename}: {str(e)}")
        return False


def write_text_file(filename: str, content: str) -> bool:
    """
    Écrit un fichier texte avec le contenu fourni.
    
    Args:
        filename: Nom du fichier à créer
        content: Contenu texte à écrire
    
    Returns:
        True si l'écriture a réussi, False sinon
    """
    filepath = GUIDELINES_DIR / filename
    
    # Vérifier si le fichier existe déjà
    if filepath.exists():
        print(f"⏭️  Déjà présent, on skip: {filename}")
        return True
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        file_size = filepath.stat().st_size / 1024  # Taille en Ko
        print(f"   ✅ Fichier créé: {filename} ({file_size:.2f} Ko)")
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur lors de l'écriture de {filename}: {str(e)}")
        return False


def main():
    """
    Fonction principale du script.
    Télécharge les PDF et crée les fichiers texte.
    """
    print("\n" + "=" * 70)
    print("📥 TÉLÉCHARGEMENT DES GUIDELINES MÉDICAUX")
    print("=" * 70)
    print(f"📁 Destination: {GUIDELINES_DIR}")
    print()
    
    # Créer le dossier s'il n'existe pas
    GUIDELINES_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✅ Dossier créé/vérifié: {GUIDELINES_DIR}\n")
    
    # Compteurs pour le récapitulatif
    pdf_downloaded = 0
    pdf_skipped = 0
    pdf_failed = 0
    txt_created = 0
    txt_skipped = 0
    txt_failed = 0
    
    # Télécharger les PDF
    print("📄 TÉLÉCHARGEMENT DES PDF")
    print("-" * 70)
    for filename, info in DOCUMENTS_URLS.items():
        result = download_pdf(filename, info)
        if result:
            if (GUIDELINES_DIR / filename).exists():
                pdf_downloaded += 1
            else:
                pdf_skipped += 1
        else:
            pdf_failed += 1
        time.sleep(1)  # Petite pause entre les téléchargements
    
    print()
    
    # Créer les fichiers texte
    print("📝 CRÉATION DES FICHIERS TEXTE")
    print("-" * 70)
    for filename, content in TEXT_DOCUMENTS.items():
        result = write_text_file(filename, content)
        if result:
            if (GUIDELINES_DIR / filename).exists():
                txt_created += 1
            else:
                txt_skipped += 1
        else:
            txt_failed += 1
    
    print()
    
    # Récapitulatif
    print("=" * 70)
    print("📊 RÉCAPITULATIF")
    print("=" * 70)
    print(f"📄 PDF:")
    print(f"   ✅ Téléchargés: {pdf_downloaded}")
    print(f"   ⏭️  Déjà présents: {pdf_skipped}")
    print(f"   ❌ Échecs: {pdf_failed}")
    print()
    print(f"📝 Fichiers texte:")
    print(f"   ✅ Créés: {txt_created}")
    print(f"   ⏭️  Déjà présents: {txt_skipped}")
    print(f"   ❌ Échecs: {txt_failed}")
    print()
    print(f"📁 Tous les fichiers sont dans: {GUIDELINES_DIR}")
    print("=" * 70)
    print("✅ Terminé!\n")


if __name__ == "__main__":
    main()

