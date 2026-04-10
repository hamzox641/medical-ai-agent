"""
Script de diagnostic pour vérifier la configuration du projet
"""

import sys
import os

print("=" * 70)
print("DIAGNOSTIC DE CONFIGURATION - MEDICAL AGENT")
print("=" * 70)

# 1. Vérifier Python
print("\n[1] Version Python:")
print(f"   {sys.version}")

# 2. Vérifier Django
print("\n[2] Installation Django:")
try:
    import django
    print(f"   ✓ Django {django.get_version()} installé")
except ImportError:
    print("   ✗ Django n'est PAS installé")
    print("   → Solution: pip install -r requirements.txt")

# 3. Vérifier les autres dépendances
print("\n[3] Dépendances principales:")
dependencies = {
    'torch': 'PyTorch',
    'torchxrayvision': 'TorchXRayVision',
    'monai': 'MONAI',
    'pydicom': 'PyDICOM',
    'rest_framework': 'Django REST Framework',
}

for module, name in dependencies.items():
    try:
        mod = __import__(module)
        version = getattr(mod, '__version__', 'N/A')
        print(f"   ✓ {name}: {version}")
    except ImportError:
        print(f"   ✗ {name} n'est PAS installé")

# 4. Vérifier le fichier .env
print("\n[4] Configuration (.env):")
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_file = os.path.join(base_dir, '.env')
if os.path.exists(env_file):
    print(f"   ✓ Fichier .env trouvé: {env_file}")
else:
    print(f"   ⚠ Fichier .env non trouvé (utilisera les valeurs par défaut)")
    print(f"   → Créez un fichier .env basé sur .env.example si nécessaire")

# 5. Vérifier la configuration Django
print("\n[5] Configuration Django:")
try:
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_agent_backend.config.settings')
    django.setup()
    
    from django.conf import settings
    print(f"   ✓ Settings chargés")
    print(f"   ✓ DEBUG: {settings.DEBUG}")
    print(f"   ✓ Base de données: {settings.DATABASES['default']['ENGINE']}")
    
    # Vérifier les apps
    from django.apps import apps
    app_labels = [app.label for app in apps.get_app_configs()]
    print(f"   ✓ Apps installées: {len(app_labels)}")
    for app in ['core', 'ai_engine', 'api']:
        if app in app_labels:
            print(f"      ✓ {app}")
        else:
            print(f"      ✗ {app} manquante")
    
    # Vérifier les modèles
    from apps.core import models as core_models
    models_list = [m.__name__ for m in core_models.__dict__.values() 
                   if isinstance(m, type) and issubclass(m, django.db.models.Model) 
                   and m._meta.app_label == 'core']
    print(f"   ✓ Modèles dans core: {models_list}")
    
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    import traceback
    traceback.print_exc()

# 6. Vérifier les migrations
print("\n[6] État des migrations:")
try:
    import django
    if 'django' in sys.modules:
        from django.core.management import call_command
        from io import StringIO
        out = StringIO()
        try:
            call_command('showmigrations', '--list', stdout=out)
            migrations = out.getvalue()
            if migrations.strip():
                print("   Migrations détectées:")
                for line in migrations.split('\n')[:10]:
                    if line.strip():
                        print(f"      {line}")
            else:
                print("   ⚠ Aucune migration détectée")
        except Exception as e:
            print(f"   ⚠ Impossible de vérifier les migrations: {e}")
except Exception as e:
    print(f"   ⚠ Erreur: {e}")

print("\n" + "=" * 70)
print("FIN DU DIAGNOSTIC")
print("=" * 70)




