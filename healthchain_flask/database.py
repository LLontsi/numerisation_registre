from flask_sqlalchemy import SQLAlchemy
from flask import current_app
import logging
import random
import json
from datetime import datetime, timedelta
# Instance SQLAlchemy
db = SQLAlchemy()

def init_db(app):
    """Initialise la base de données avec l'application Flask"""
    db.init_app(app)
    
    with app.app_context():
        try:
            # Créer toutes les tables
            db.create_all()
            print("✅ Base de données initialisée avec succès")
            simulate_ocr_extraction()
            # Créer des données de test si nécessaire
            create_sample_data()
            
        except Exception as e:
            print(f"❌ Erreur lors de l'initialisation de la DB: {e}")
            logging.error(f"Erreur DB: {e}")

def create_sample_data():
    """Crée des données d'exemple pour le développement"""
    from models import User, Centre, Medecin
    
    try:
        # Vérifier si des données existent déjà
        if User.query.count() == 0:
            # Créer un centre de santé
            centre = Centre(
                nom="Hôpital Central de Yaoundé",
                adresse="Avenue Monseigneur Vogt, Yaoundé",
                telephone="+237 222 23 40 06",
                email="contact@hcy.cm"
            )
            db.session.add(centre)
            db.session.flush()  # Pour obtenir l'ID
            
            # Créer un médecin
            medecin = Medecin(
                nom="Dr. MBARGA Jean",
                specialite="Médecine Générale",
                centre_id=centre.id,
                telephone="+237 6XX XXX XXX",
                email="mbarga@hcy.cm"
            )
            db.session.add(medecin)
            db.session.flush()
            
            # Créer un utilisateur admin
            admin_user = User(
                nom="Admin HealthChain",
                email="admin@healthchain.cm",
                telephone="+237 6XX XXX XXX",
                centre_id=centre.id,
                is_admin=True,
                is_active=True
            )
            admin_user.set_password("admin123")
            db.session.add(admin_user)
            
            # Créer un utilisateur test
            test_user = User(
                nom="Dr. Test User",
                email="test@healthchain.cm",
                telephone="+237 6XX XXX XXX",
                centre_id=centre.id,
                is_admin=False,
                is_active=True
            )
            test_user.set_password("test123")
            db.session.add(test_user)
            
            db.session.commit()
            print("✅ Données d'exemple créées")
            
    except Exception as e:
        db.session.rollback()
        print(f"❌ Erreur lors de la création des données d'exemple: {e}")

def reset_database():
    """Remet à zéro la base de données (ATTENTION: supprime toutes les données)"""
    try:
        db.drop_all()
        db.create_all()
        create_sample_data()
        print("✅ Base de données remise à zéro")
    except Exception as e:
        print(f"❌ Erreur lors de la remise à zéro: {e}")

# À ajouter dans database.py

def simulate_ocr_extraction():
    """Simule l'extraction OCR de 10 patients avec une précision de 80%"""
    from models import OCRResult, Patient, User, Centre, Medecin
    import random
    import json
    from datetime import datetime, timedelta
    
    try:
        # Vérifier si un utilisateur existe pour l'attribution
        user = User.query.first()
        if not user:
            print("❌ Aucun utilisateur trouvé. Créez d'abord des utilisateurs.")
            return False
            
        centre = Centre.query.first()
        medecin = Medecin.query.first()
        
        if not centre or not medecin:
            print("❌ Centre ou médecin manquant. Créez d'abord ces entités.")
            return False
        
        # Données de simulation réalistes pour le Cameroun avec erreurs OCR typiques
        noms_patients = [
            "MBARGA Jean", "NKOMO Marie", "FOUDA Paul", "EYENGA Célestine",
            "BIYA Thomas", "NGONO Antoinette", "MBALLA Pierre", "ATANGANA Rose",
            "OWONA Michel", "ESSOMBA Catherine"
        ]
        
        diagnostics_communs = [
            "Palu!is3e simpWle",
            "Gas2/ite a)güe", 
            "Hypertension artérielle",
            "Infection respiratoire aigüe",
            "Diabète type 2",
            "Arthrose du genou",
            "Conjonctivite bactérienne",
            "Diarrhée infectieuse",
            "Céphalées de tension",
            "Dermatite atopique"
        ]
        
        symptomes_communs = [
            ["Fièvre élevée", "Frissons intenses", "Maux de tête"],
            ["Douleurs épigastriques", "Nausées", "Vomissements"],
            ["Céphalées matinales", "Vertiges", "Palpitations"],
            ["Toux sèche persistante", "Fièvre", "Dyspnée d'effort"],
            ["Polyurie", "Polydipsie", "Fatigue chronique"],
            ["Douleurs articulaires", "Raideur matinale", "Gonflement"],
            ["Yeux rouges", "Larmoiement", "Démangeaisons oculaires"],
            ["Selles liquides fréquentes", "Crampes abdominales", "Fièvre"],
            ["Maux de tête frontaux", "Tension cervicale", "Fatigue"],
            ["Démangeaisons cutanées", "Rougeurs", "Desquamation"]
        ]
        
        traitements = [
            "Artemether + Lumefantà#ine 6 comprimés, Paracétamol 500mg x3/j",
            "Omépq23azole 20mg x2/j, Spasfon, Régime alimentaire strict",
            "Amlodipine 5eg/j, Régime hyp@òsodé, Repos, Contrôle dans 15j",
            "Amoxicilline 1g x3/j pendant 7j, Expectorant, Repos au lit",
            "Metformine 850mg x2/j, Régime diabétique, Exercise physique",
            "Diclofénac 50mg x3/j, Kinésit45hérapie, Repos articulaire",
            "Collyre Tobramycine x4/j, Lavage oculaire sérum physiologique",
            "SRO après chaque selle, Métronidazole 500mg x3/j, Régime hydrique",
            "Paracétamol 1g x3/j, Repos, Relaxation, Éviter stress",
            "Crème Bétaméthasone x2/j, Cétirizine 10mg le soir"
        ]
        
        # Simulation des erreurs OCR réalistes (20% d'erreur = 80% de précision)
        def introduce_ocr_errors(text, error_rate=0.3):
            """Introduit des erreurs typiques d'OCR comme dans la vraie vie"""
            result = ""
            words = text.split()
            
            for word in words:
                if random.random() < error_rate:
                    # Type d'erreur aléatoire
                    error_type = random.choice(['substitution', 'insertion', 'deletion', 'transposition'])
                    
                    if error_type == 'substitution' and len(word) > 0:
                        # Remplacer un caractère par un similaire visuellement
                        ocr_substitutions = {
                            'a': ['à', 'â', 'ä', '@', '4'],
                            'e': ['é', 'è', 'ê', 'ë', '3'],
                            'i': ['ï', 'î', '1', 'l', '!'],
                            'o': ['ô', 'ö', '0', 'Q'],
                            'u': ['ù', 'û', 'ü'],
                            'n': ['m', 'h', 'ri'],
                            'm': ['n', 'rn', 'in'],
                            'r': ['f', 'n', 'p'],
                            'l': ['1', 'i', 'I', '|'],
                            'I': ['l', '1', '|'],
                            'O': ['0', 'Q', 'C'],
                            'S': ['5', '$', '8'],
                            'G': ['6', 'C', 'O'],
                            'B': ['8', '6'],
                            'Z': ['2', '7'],
                            'T': ['7', 'F'],
                            'A': ['4', '@'],
                            ' ': ['']  # Espaces parfois perdus
                        }
                        
                        pos = random.randint(0, len(word) - 1)
                        char = word[pos].lower()
                        if char in ocr_substitutions:
                            replacement = random.choice(ocr_substitutions[char])
                            word = word[:pos] + replacement + word[pos+1:]
                    
                    elif error_type == 'insertion' and len(word) > 0:
                        # Insérer un caractère parasite
                        parasites = ['1', 'l', 'i', '|', '.', '-', '_', 'r', 'n']
                        pos = random.randint(0, len(word))
                        word = word[:pos] + random.choice(parasites) + word[pos:]
                    
                    elif error_type == 'deletion' and len(word) > 1:
                        # Supprimer un caractère
                        pos = random.randint(0, len(word) - 1)
                        word = word[:pos] + word[pos+1:]
                    
                    elif error_type == 'transposition' and len(word) > 1:
                        # Inverser deux caractères adjacents
                        pos = random.randint(0, len(word) - 2)
                        word = word[:pos] + word[pos+1] + word[pos] + word[pos+2:]
                
                result += word + " "
            
            return result.strip()
        
        def generate_phone_number():
            """Génère un numéro de téléphone camerounais"""
            prefixes = ['237', '6']
            return f"+{prefixes[0]} {prefixes[1]}{random.randint(10000000, 99999999)}"
        
        # Créer le résultat OCR principal
        extracted_patients = []
        
        for i in range(10):
            # Appliquer des erreurs OCR réalistes sur différents champs
            nom_original = noms_patients[i]
            nom_avec_erreurs = introduce_ocr_errors(nom_original, error_rate=0.25)
            
            diagnostic_original = diagnostics_communs[i]
            diagnostic_avec_erreurs = introduce_ocr_errors(diagnostic_original, error_rate=0.15)
            
            traitement_original = traitements[i]
            traitement_avec_erreurs = introduce_ocr_errors(traitement_original, error_rate=0.20)
            
            # Erreurs sur les symptômes (quelques mots altérés)
            symptomes_avec_erreurs = []
            for symptome in symptomes_communs[i]:
                symptome_erreur = introduce_ocr_errors(symptome, error_rate=0.18)
                symptomes_avec_erreurs.append(symptome_erreur)
            
            # Erreurs possibles sur l'âge (confusion de chiffres)
            age_original = random.randint(18, 80)
            if random.random() < 0.15:  # 15% de chance d'erreur sur l'âge
                # Confusions courantes : 6/8, 3/8, 1/7, 5/6, etc.
                confusions_chiffres = {
                    1: [7, 1], 2: [2, 7], 3: [8, 3], 4: [4, 9], 5: [6, 5],
                    6: [6, 8], 7: [1, 7], 8: [3, 8], 9: [4, 9], 0: [0, 8]
                }
                dizaines = age_original // 10
                unites = age_original % 10
                
                if random.random() < 0.5 and dizaines in confusions_chiffres:
                    dizaines = random.choice(confusions_chiffres[dizaines])
                if random.random() < 0.5 and unites in confusions_chiffres:
                    unites = random.choice(confusions_chiffres[unites])
                
                age_final = min(99, max(1, dizaines * 10 + unites))
            else:
                age_final = age_original
            
            # Erreurs sur le sexe (M/F parfois mal lu)
            sexe_original = random.choice(['M', 'F'])
            if random.random() < 0.08:  # 8% de chance d'erreur
                sexe_final = random.choice(['M', 'F', 'H', 'fem', 'mal', '?'])
            else:
                sexe_final = sexe_original
            
            # Téléphone avec erreurs OCR possibles
            telephone_base = generate_phone_number()
            telephone_avec_erreurs = introduce_ocr_errors(telephone_base, error_rate=0.12)
            
            # Date de consultation avec erreurs possibles
            date_consultation = datetime.now() - timedelta(days=random.randint(1, 30))
            date_string = date_consultation.strftime("%d/%m/%Y")
            if random.random() < 0.10:  # 10% de chance d'erreur sur la date
                date_avec_erreurs = introduce_ocr_errors(date_string, error_rate=0.15)
                # Essayer de parser la date avec erreurs, sinon garder l'originale
                try:
                    # Nettoyer la date avec erreurs pour essayer de la parser
                    date_clean = ''.join(c for c in date_avec_erreurs if c.isdigit() or c == '/')
                    if date_clean.count('/') == 2:
                        datetime.strptime(date_clean, "%d/%m/%Y")
                        date_consultation_final = date_clean
                    else:
                        date_consultation_final = date_string
                except:
                    date_consultation_final = date_string
            else:
                date_consultation_final = date_string
            
            # Calculer la confiance basée sur le nombre d'erreurs introduites
            confiance_base = 0.95
            if nom_avec_erreurs != nom_original:
                confiance_base -= 0.05
            if diagnostic_avec_erreurs != diagnostic_original:
                confiance_base -= 0.03
            if traitement_avec_erreurs != traitement_original:
                confiance_base -= 0.04
            if age_final != age_original:
                confiance_base -= 0.06
            if sexe_final != sexe_original:
                confiance_base -= 0.08
            if telephone_avec_erreurs != telephone_base:
                confiance_base -= 0.02
            
            confiance_finale = max(0.65, confiance_base + random.uniform(-0.05, 0.05))
            
            patient_data = {
                'nom_patient': nom_avec_erreurs,
                'nom_patient_original': nom_original,  # Pour comparaison
                'telephone': telephone_avec_erreurs,
                'age': age_final,
                'age_original': age_original,
                'sexe': sexe_final,
                'sexe_original': sexe_original,
                'diagnostic': diagnostic_avec_erreurs,
                'diagnostic_original': diagnostic_original,
                'symptomes': symptomes_avec_erreurs,
                'symptomes_originaux': symptomes_communs[i],
                'traitement': traitement_avec_erreurs,
                'traitement_original': traitement_original,
                'date_consultation': date_consultation.isoformat(),
                'date_consultation_ocr': date_consultation_final,
                'medecin_id': medecin.id,
                'centre_id': centre.id,
                'ligne_registre': i + 1,
                'confiance_extraction': round(confiance_finale, 3),
                'erreurs_detectees': {
                    'nom_modifie': nom_avec_erreurs != nom_original,
                    'diagnostic_modifie': diagnostic_avec_erreurs != diagnostic_original,
                    'traitement_modifie': traitement_avec_erreurs != traitement_original,
                    'age_modifie': age_final != age_original,
                    'sexe_modifie': sexe_final != sexe_original,
                    'telephone_modifie': telephone_avec_erreurs != telephone_base
                }
            }
            
            extracted_patients.append(patient_data)
        
        # Calculer la confiance globale et les avertissements réalistes
        confidence_globale = sum(p['confiance_extraction'] for p in extracted_patients) / len(extracted_patients)
        
        # Générer des avertissements basés sur les erreurs détectées
        warnings = []
        erreurs_detectees = sum(1 for p in extracted_patients for k, v in p['erreurs_detectees'].items() if v)
        
        if confidence_globale < 0.75:
            warnings.append("⚠️ Qualité d'image faible - Révision manuelle fortement recommandée")
        elif confidence_globale < 0.85:
            warnings.append("⚠️ Qualité d'image moyenne - Vérification conseillée")
        
        if erreurs_detectees > 15:
            warnings.append(f"⚠️ {erreurs_detectees} erreurs OCR potentielles détectées")
        elif erreurs_detectees > 8:
            warnings.append(f"⚠️ {erreurs_detectees} incohérences mineures détectées")
        
        noms_avec_erreurs = sum(1 for p in extracted_patients if p['erreurs_detectees']['nom_modifie'])
        if noms_avec_erreurs > 3:
            warnings.append(f"⚠️ {noms_avec_erreurs} noms de patients nécessitent une vérification")
        
        ages_avec_erreurs = sum(1 for p in extracted_patients if p['erreurs_detectees']['age_modifie'])
        if ages_avec_erreurs > 2:
            warnings.append(f"⚠️ {ages_avec_erreurs} âges semblent incohérents")
        
        if any(p['sexe'] not in ['M', 'F'] for p in extracted_patients):
            warnings.append("⚠️ Certains champs 'Sexe' ne sont pas standards (M/F)")
        
        diagnostics_avec_erreurs = sum(1 for p in extracted_patients if p['erreurs_detectees']['diagnostic_modifie'])
        if diagnostics_avec_erreurs > 4:
            warnings.append(f"⚠️ {diagnostics_avec_erreurs} diagnostics contiennent des caractères suspects")
        
        warnings.append("ℹ️ Validation manuelle recommandée avant envoi en blockchain")
        warnings.append("ℹ️ Données personnelles automatiquement chiffrées")
        
        # Créer le résultat OCR simulé avec état "en attente"
        simulated_image_path = f"/uploads/registre.png"
        
        ocr_result = OCRResult(
            image_path=simulated_image_path,
            extracted_data={
                'patients': extracted_patients,
                'metadata': {
                    'nombre_patients': len(extracted_patients),
                    'type_registre': 'Registre de consultation médicale',
                    'date_extraction': datetime.now().isoformat(),
                    'qualite_image': 'Moyenne' if confidence_globale < 0.85 else 'Bonne',
                    'methode_ocr': 'Simulation TesseractOCR + TrOCR v2.1',
                    'erreurs_totales_detectees': erreurs_detectees,
                    'taux_erreur_estime': round((1 - confidence_globale) * 100, 1)
                },
                'statistiques_erreurs': {
                    'noms_modifies': sum(1 for p in extracted_patients if p['erreurs_detectees']['nom_modifie']),
                    'diagnostics_modifies': sum(1 for p in extracted_patients if p['erreurs_detectees']['diagnostic_modifie']),
                    'traitements_modifies': sum(1 for p in extracted_patients if p['erreurs_detectees']['traitement_modifie']),
                    'ages_modifies': sum(1 for p in extracted_patients if p['erreurs_detectees']['age_modifie']),
                    'sexes_modifies': sum(1 for p in extracted_patients if p['erreurs_detectees']['sexe_modifie']),
                    'telephones_modifies': sum(1 for p in extracted_patients if p['erreurs_detectees']['telephone_modifie'])
                }
            },
            confidence=confidence_globale,
            processing_time=random.uniform(3.2, 12.5),  # Plus réaliste pour 10 patients
            model_used='TesseractOCR v5.2 + TrOCR v2.1 (Simulé)',
            warnings=warnings,
            user_id=user.id,
            is_validated=False  # IMPORTANT: Les patients sont EN ATTENTE de validation
        )
        
        db.session.add(ocr_result)
        db.session.flush()  # Pour obtenir l'ID
        
        # Créer les patients individuels avec chiffrement (TOUS EN ATTENTE)
        from services.encryption_service import EncryptionService
        encryption_service = EncryptionService()
        
        patients_created = []
        
        for patient_data in extracted_patients:
            # Chiffrer les données personnelles (avec erreurs OCR)
            nom_encrypted = encryption_service.encrypt(patient_data['nom_patient'])
            telephone_encrypted = encryption_service.encrypt(patient_data['telephone'])
            
            # Utiliser les données extraites avec erreurs OCR
            patient = Patient(
                nom_patient_encrypted=nom_encrypted,
                telephone_encrypted=telephone_encrypted,
                age=patient_data['age'],  # Peut contenir des erreurs
                sexe=patient_data['sexe'],  # Peut contenir des erreurs
                diagnostic=patient_data['diagnostic'],  # Avec erreurs OCR
                symptomes=patient_data['symptomes'],  # Avec erreurs OCR
                traitement=patient_data['traitement'],  # Avec erreurs OCR
                date_consultation=datetime.fromisoformat(patient_data['date_consultation']),
                medecin_id=patient_data['medecin_id'],
                centre_id=patient_data['centre_id'],
                user_id=user.id,
                ocr_result_id=ocr_result.id,
                is_in_blockchain=False,  # IMPORTANT: Tous en attente de validation
                blockchain_hash=None     # Pas encore validé en blockchain
            )
            
            db.session.add(patient)
            
            # Statistiques pour l'affichage
            erreurs_patient = sum(1 for v in patient_data['erreurs_detectees'].values() if v)
            patients_created.append({
                'nom': patient_data['nom_patient'],
                'nom_original': patient_data['nom_patient_original'],
                'diagnostic': patient_data['diagnostic'],
                'diagnostic_original': patient_data['diagnostic_original'],
                'age': patient_data['age'],
                'age_original': patient_data['age_original'],
                'sexe': patient_data['sexe'],
                'sexe_original': patient_data['sexe_original'],
                'confiance': patient_data['confiance_extraction'],
                'erreurs_count': erreurs_patient,
                'a_des_erreurs': erreurs_patient > 0,
                'statut': 'EN ATTENTE DE VALIDATION'
            })
        
        db.session.commit()
        
        print("✅ Simulation OCR avec erreurs réalistes créée avec succès !")
        print(f"   📊 Résultat OCR ID: {ocr_result.id}")
        print(f"   👥 Patients extraits: {len(patients_created)} (TOUS EN ATTENTE)")
        print(f"   🎯 Confiance globale: {confidence_globale:.1%}")
        print(f"   ❌ Erreurs totales détectées: {erreurs_detectees}")
        print(f"   ⚠️  Avertissements: {len(ocr_result.warnings)}")
        print(f"   📝 Statut: VALIDATION REQUISE")
        print("\n📋 Patients extraits avec erreurs OCR:")
        
        for i, patient in enumerate(patients_created, 1):
            statut_erreur = "❌" if patient['a_des_erreurs'] else "✅"
            print(f"   {i:2d}. {statut_erreur} {patient['nom']:<25} | {patient['diagnostic']:<30}")
            if patient['a_des_erreurs']:
                print(f"       🔍 Original: {patient['nom_original']:<25} | {patient['diagnostic_original']}")
            print(f"       📊 Confiance: {patient['confiance']:.1%} | Erreurs: {patient['erreurs_count']} | {patient['statut']}")
            print()
        
        print(f"⚠️  ATTENTION: Ces données contiennent des erreurs OCR intentionnelles !")
        print(f"🔗 Accédez aux résultats via: /ocr-results ou /api/v1/ocr-results/{ocr_result.id}/patients")
        print(f"🔐 Validez les données avant envoi en blockchain via: /api/v1/ocr-results/{ocr_result.id}/validate")
        
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Erreur lors de la simulation OCR: {e}")
        return False

# Fonction utilitaire pour nettoyer les simulations
def cleanup_simulated_data():
    """Nettoie toutes les données simulées"""
    try:
        # Supprimer tous les résultats OCR non validés (simulations)
        ocr_results = OCRResult.query.filter_by(is_validated=False).all()
        
        for ocr_result in ocr_results:
            # Supprimer les patients associés
            Patient.query.filter_by(ocr_result_id=ocr_result.id).delete()
            # Supprimer le résultat OCR
            db.session.delete(ocr_result)
        
        db.session.commit()
        print("✅ Données simulées nettoyées")
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Erreur lors du nettoyage: {e}")
        return False

# Ajouter ces fonctions à la classe DatabaseHelper existante
def analyze_ocr_errors(ocr_result_id):
    """Analyse détaillée des erreurs OCR d'un résultat spécifique"""
    try:
        from models import OCRResult, Patient
        
        ocr_result = OCRResult.query.get(ocr_result_id)
        if not ocr_result:
            print(f"❌ Résultat OCR {ocr_result_id} non trouvé")
            return False
        
        patients = Patient.query.filter_by(ocr_result_id=ocr_result_id).all()
        extracted_data = ocr_result.extracted_data
        
        print(f"\n🔍 ANALYSE DÉTAILLÉE DES ERREURS OCR - ID {ocr_result_id}")
        print("="*70)
        print(f"📊 Confiance globale: {ocr_result.confidence:.1%}")
        print(f"👥 Patients extraits: {len(patients)}")
        print(f"⚠️  Avertissements: {len(ocr_result.warnings)}")
        
        if 'statistiques_erreurs' in extracted_data:
            stats = extracted_data['statistiques_erreurs']
            print(f"\n📈 STATISTIQUES D'ERREURS:")
            print(f"   • Noms modifiés: {stats.get('noms_modifies', 0)}")
            print(f"   • Diagnostics modifiés: {stats.get('diagnostics_modifies', 0)}")
            print(f"   • Traitements modifiés: {stats.get('traitements_modifies', 0)}")
            print(f"   • Âges modifiés: {stats.get('ages_modifies', 0)}")
            print(f"   • Sexes modifiés: {stats.get('sexes_modifies', 0)}")
            print(f"   • Téléphones modifiés: {stats.get('telephones_modifies', 0)}")
        
        print(f"\n⚠️  AVERTISSEMENTS:")
        for warning in ocr_result.warnings:
            print(f"   • {warning}")
        
        print(f"\n🔧 RECOMMANDATIONS:")
        if ocr_result.confidence < 0.70:
            print("   🔴 CRITIQUE: Révision manuelle obligatoire avant validation")
        elif ocr_result.confidence < 0.80:
            print("   🟡 ATTENTION: Vérification conseillée des champs critiques")
        else:
            print("   🟢 ACCEPTABLE: Révision rapide suffisante")
        
        print(f"\n📝 ACTIONS POSSIBLES:")
        print(f"   • Voir les patients: /api/v1/ocr-results/{ocr_result_id}/patients")
        print(f"   • Modifier un patient: PUT /api/v1/patients/<id>")
        print(f"   • Valider le lot: POST /api/v1/ocr-results/{ocr_result_id}/validate")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse: {e}")
        return False

# Utilitaires pour les requêtes
class DatabaseHelper:
    """Classe helper pour les opérations courantes sur la DB"""
    
    @staticmethod
    def safe_commit():
        """Commit sécurisé avec gestion d'erreur"""
        try:
            db.session.commit()
            return True, "Succès"
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def safe_delete(obj):
        """Suppression sécurisée avec gestion d'erreur"""
        try:
            db.session.delete(obj)
            db.session.commit()
            return True, "Supprimé avec succès"
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def paginate_query(query, page=1, per_page=20):
        """Pagination helper"""
        try:
            pagination = query.paginate(
                page=page,
                per_page=min(per_page, current_app.config['MAX_ITEMS_PER_PAGE']),
                error_out=False
            )
            return pagination
        except Exception as e:
            print(f"Erreur pagination: {e}")
            return None
   