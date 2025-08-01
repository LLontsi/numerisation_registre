import pandas as pd
import numpy as np
import json
import os
import hashlib
from datetime import datetime
from database import db
from models import Patient, OCRResult, BlockchainTransaction
from config import Config
import pickle
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

class DatasetService:
    """Service de génération de datasets pour ML"""
    
    def __init__(self):
        self.export_folder = getattr(Config, 'EXPORT_FOLDER', 'exports')
        os.makedirs(self.export_folder, exist_ok=True)
    
    def create_tabular_dataset(self):
        """Crée un dataset tabulaire à partir des transactions blockchain"""
        try:
            # Récupérer toutes les transactions blockchain au lieu des patients
            transactions = BlockchainTransaction.query.filter_by(is_verified=True).all()
            
            if not transactions:
                raise Exception("Aucune transaction blockchain disponible")
            
            data = []
            for tx in transactions:
                tx_data = tx.data
                
                # Extraire les données depuis la transaction blockchain
                row = {
                    'id': tx.id,
                    'patient_hash': tx.hash[:16],  # Hash tronqué pour identifier
                    'age': tx_data.get('age'),
                    'sexe': tx_data.get('sexe'),
                    'diagnostic': tx_data.get('diagnostic', ''),
                    'symptomes': ','.join(tx_data.get('symptomes', [])) if tx_data.get('symptomes') else '',
                    'traitement': tx_data.get('traitement', ''),
                    'centre_id': tx_data.get('centre_id'),
                    'medecin_id': tx_data.get('medecin_id'),
                    'date_consultation': tx_data.get('date_consultation', ''),
                    'confidence_ocr': tx_data.get('confidence_ocr', 0),
                    'date_validation': tx_data.get('date_validation', tx.timestamp.isoformat()),
                    'block_number': tx.block_number,
                    'blockchain_hash': tx.hash,
                    'has_blockchain': 1,
                    'data_source': 'blockchain'
                }
                
                # Ajouter mois et saison si date disponible
                if tx_data.get('date_consultation'):
                    try:
                        date_consultation = datetime.fromisoformat(tx_data['date_consultation'])
                        row['mois'] = date_consultation.month
                        row['saison'] = self.get_season(date_consultation.month)
                    except:
                        row['mois'] = None
                        row['saison'] = 'unknown'
                else:
                    row['mois'] = None
                    row['saison'] = 'unknown'
                
                data.append(row)
            
            # Créer DataFrame
            df = pd.DataFrame(data)
            
            # Ajouter des features dérivées
            df = self.add_derived_features(df)
            
            # Statistiques
            stats = self.calculate_dataset_statistics(df)
            
            # Sauvegarder
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'healthchain_tabular_dataset_{timestamp}.csv'
            filepath = os.path.join(self.export_folder, filename)
            
            df.to_csv(filepath, index=False, encoding='utf-8')
            
            return {
                'success': True,
                'file_path': filepath,
                'format': 'csv',
                'size': len(df),
                'columns': df.columns.tolist(),
                'statistics': stats
            }
            
        except Exception as e:
            print(f"Erreur création dataset tabulaire: {e}")
            return {'success': False, 'error': str(e)}
    
    def create_image_dataset(self):
        """Crée un dataset d'images organisé par diagnostic avec génération d'images depuis les embeddings"""
        try:
            # Récupérer les données NLP depuis la blockchain
            transactions = BlockchainTransaction.query.filter_by(is_verified=True).all()
            
            if not transactions:
                raise Exception("Aucune transaction blockchain disponible pour créer les images")
            
            # Organiser les données par diagnostic
            diagnostic_data = {}
            
            for tx in transactions:
                tx_data = tx.data
                diagnostic = tx_data.get('diagnostic', 'unknown')
                
                # Nettoyer le nom du diagnostic pour créer un nom de dossier valide
                diagnostic_clean = self.clean_filename(diagnostic)
                
                if diagnostic_clean not in diagnostic_data:
                    diagnostic_data[diagnostic_clean] = []
                
                # Données pour génération d'image
                patient_info = {
                    'id': tx.id,
                    'diagnostic': diagnostic,
                    'symptomes': tx_data.get('symptomes', []),
                    'traitement': tx_data.get('traitement', ''),
                    'age': tx_data.get('age', 0),
                    'sexe': tx_data.get('sexe', ''),
                    'confidence': tx_data.get('confidence_ocr', 0.8),
                    'hash': tx.hash[:8]
                }
                
                diagnostic_data[diagnostic_clean].append(patient_info)
            
            if not diagnostic_data:
                raise Exception("Aucune donnée de diagnostic trouvée")
            
            # Créer la structure de dossiers et générer les images
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            base_folder = os.path.join(self.export_folder, f'healthchain_images_dataset_{timestamp}')
            os.makedirs(base_folder, exist_ok=True)
            
            # Statistiques du dataset
            total_images = 0
            dataset_metadata = {
                'created_at': datetime.now().isoformat(),
                'total_classes': len(diagnostic_data),
                'classes': {},
                'dataset_type': 'medical_diagnostic_images',
                'source': 'blockchain_embeddings'
            }
            
            # Créer les images pour chaque diagnostic
            for diagnostic, patients in diagnostic_data.items():
                diagnostic_folder = os.path.join(base_folder, diagnostic)
                os.makedirs(diagnostic_folder, exist_ok=True)
                
                images_created = 0
                
                for i, patient in enumerate(patients):
                    # Générer une image basée sur les données du patient
                    image_path = os.path.join(diagnostic_folder, f'{patient["hash"]}_patient_{i+1}.png')
                    
                    success = self.generate_medical_image(patient, image_path)
                    if success:
                        images_created += 1
                        total_images += 1
                
                dataset_metadata['classes'][diagnostic] = {
                    'original_name': patients[0]['diagnostic'],
                    'sample_count': images_created,
                    'folder_path': diagnostic
                }
                
                print(f"✅ Classe '{diagnostic}': {images_created} images créées")
            
            # Créer le fichier metadata.json
            metadata_path = os.path.join(base_folder, 'metadata.json')
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(dataset_metadata, f, ensure_ascii=False, indent=2)
            
            # Créer le fichier README.txt
            readme_path = os.path.join(base_folder, 'README.txt')
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(f"""Dataset d'Images Médicales HealthChain
========================================

Créé le: {datetime.now().strftime('%d/%m/%Y à %H:%M')}
Source: Blockchain HealthChain

Structure du dataset:
--------------------
- {len(diagnostic_data)} classes (diagnostics médicaux)
- {total_images} images au total
- Format: PNG 256x256 pixels
- Organisation: Un dossier par classe

Classes disponibles:
-------------------
""")
                for diagnostic, info in dataset_metadata['classes'].items():
                    f.write(f"- {diagnostic}/ ({info['sample_count']} images): {info['original_name']}\n")
                
                f.write(f"""
Utilisation:
-----------
Ce dataset peut être utilisé pour:
- Classification d'images médicales
- Entraînement de modèles CNN
- Analyse de diagnostics par image
- Recherche en IA médicale

Fichiers inclus:
---------------
- metadata.json: Métadonnées complètes du dataset
- README.txt: Ce fichier d'information
- [diagnostic]/: Dossiers contenant les images par classe
""")
            
            # Créer l'archive ZIP
            zip_filename = f'healthchain_medical_images_{timestamp}.zip'
            zip_filepath = os.path.join(self.export_folder, zip_filename)
            
            self.create_zip_archive(base_folder, zip_filepath)
            
            # Nettoyer le dossier temporaire
            import shutil
            shutil.rmtree(base_folder)
            
            # Statistiques finales
            stats = {
                'total_images': total_images,
                'total_classes': len(diagnostic_data),
                'classes_distribution': {k: v['sample_count'] for k, v in dataset_metadata['classes'].items()},
                'image_format': 'PNG',
                'image_size': '256x256',
                'archive_format': 'ZIP',
                'dataset_type': 'medical_diagnostic_classification'
            }
            
            print(f"✅ Dataset d'images créé: {total_images} images, {len(diagnostic_data)} classes")
            print(f"📦 Archive ZIP: {zip_filename}")
            
            return {
                'success': True,
                'file_path': zip_filepath,
                'format': 'zip',
                'size': total_images,
                'columns': ['diagnostic_class', 'image_files'],
                'statistics': stats,
                'download_ready': True
            }
            
        except Exception as e:
            print(f"Erreur création dataset images: {e}")
            return {'success': False, 'error': str(e)}

    def create_medical_nlp_dataset(self):
        """Crée un dataset NLP médical à partir des transactions blockchain"""
        try:
            # Récupérer toutes les transactions blockchain
            transactions = BlockchainTransaction.query.filter_by(is_verified=True).all()
            
            if not transactions:
                raise Exception("Aucune transaction blockchain disponible")
            
            data = []
            for tx in transactions:
                tx_data = tx.data
                
                # Extraire les textes médicaux
                row = {
                    'id': tx.id,
                    'transaction_hash': tx.hash[:16],
                    'diagnostic': tx_data.get('diagnostic', ''),
                    'symptomes': ', '.join(tx_data.get('symptomes', [])) if tx_data.get('symptomes') else '',
                    'traitement': tx_data.get('traitement', ''),
                    'age_patient': int(tx_data.get('age', 0)) if tx_data.get('age') else None,
                    'sexe_patient': tx_data.get('sexe'),
                    'confidence_ocr': float(tx_data.get('confidence_ocr', 0)) if tx_data.get('confidence_ocr') else 0.0,
                    'date_consultation': tx_data.get('date_consultation', ''),
                    'block_number': int(tx.block_number),
                    'timestamp': tx.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'has_symptoms': 1 if tx_data.get('symptomes') else 0
                }
                
                # Texte combiné pour analyse NLP
                combined_text = f"{row['diagnostic']} {row['symptomes']} {row['traitement']}"
                row['combined_medical_text'] = combined_text.strip()
                row['text_length'] = len(combined_text)
                row['word_count'] = len(combined_text.split())
                
                data.append(row)
            
            # Créer DataFrame
            df = pd.DataFrame(data)
            
            # Ajouter des features NLP avec conversion explicite
            if not df.empty:
                # Analyse de sentiment médical (simple)
                df['urgency_indicators'] = df['combined_medical_text'].apply(
                    lambda x: len([word for word in ['urgent', 'grave', 'sévère', 'aigu', 'critique'] 
                                if word.lower() in x.lower()])
                ).astype(int)
                
                # Complexité du vocabulaire médical
                medical_terms = ['paludisme', 'gastrite', 'pneumonie', 'hypertension', 'diabète', 
                            'infection', 'inflammation', 'douleur', 'fièvre', 'traitement']
                df['medical_complexity'] = df['combined_medical_text'].apply(
                    lambda x: len([term for term in medical_terms if term.lower() in x.lower()])
                ).astype(int)
            
            # Statistiques avec conversion Python native
            stats = {
                'total_texts': int(len(df)),
                'average_text_length': float(df['text_length'].mean()) if not df.empty else 0.0,
                'total_words': int(df['word_count'].sum()) if not df.empty else 0,
                'unique_diagnostics': int(df['diagnostic'].nunique()) if not df.empty else 0,
                'confidence_distribution': {
                    k: float(v) for k, v in df['confidence_ocr'].describe().to_dict().items()
                } if not df.empty else {}
            }
            
            # Sauvegarder
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'healthchain_medical_nlp_{timestamp}.json'
            filepath = os.path.join(self.export_folder, filename)
            
            # Convertir le DataFrame en types Python natifs pour JSON
            records = []
            for _, row in df.iterrows():
                record = {}
                for col, val in row.items():
                    if pd.isna(val):
                        record[col] = None
                    elif isinstance(val, (pd.Int64Dtype, np.integer)):
                        record[col] = int(val)
                    elif isinstance(val, (pd.Float64Dtype, np.floating)):
                        record[col] = float(val)
                    else:
                        record[col] = val
                records.append(record)
            
            # Sauvegarder en JSON pour faciliter le traitement NLP
            nlp_data = {
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'total_records': int(len(df)),
                    'source': 'HealthChain Blockchain',
                    'type': 'medical_nlp_dataset'
                },
                'statistics': stats,
                'data': records
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(nlp_data, f, ensure_ascii=False, indent=2)
            
            return {
                'success': True,
                'file_path': filepath,
                'format': 'json',
                'size': len(df),
                'columns': df.columns.tolist() if not df.empty else [],
                'statistics': stats
            }
            
        except Exception as e:
            print(f"Erreur création dataset NLP: {e}")
            return {'success': False, 'error': str(e)}

    def clean_filename(self, filename):
        """Nettoie un nom de fichier pour le système de fichiers"""
        import re
        # Remplacer les caractères non alphanumériques par des underscores
        clean = re.sub(r'[^\w\s-]', '', filename)
        clean = re.sub(r'[-\s]+', '_', clean)
        return clean.lower()[:50]  # Limiter la longueur

    def generate_medical_image(self, patient_data, output_path):
        """Génère une image médicale synthétique basée sur les données du patient"""
        try:
            from PIL import Image, ImageDraw
            import random
            
            # Créer une image 256x256
            img = Image.new('RGB', (256, 256), color='white')
            draw = ImageDraw.Draw(img)
            
            # Couleurs basées sur le diagnostic
            diagnostic = patient_data['diagnostic'].lower()
            
            # Schéma de couleurs par type de diagnostic
            color_schemes = {
                'paludisme': [(255, 200, 200), (200, 150, 150), (150, 100, 100)],  # Rouge
                'gastrite': [(200, 255, 200), (150, 200, 150), (100, 150, 100)],   # Vert
                'hypertension': [(200, 200, 255), (150, 150, 200), (100, 100, 150)], # Bleu
                'diabète': [(255, 255, 200), (200, 200, 150), (150, 150, 100)],    # Jaune
                'pneumonie': [(255, 220, 200), (200, 170, 150), (150, 120, 100)],  # Orange
                'arthrose': [(220, 200, 255), (170, 150, 200), (120, 100, 150)],   # Violet
                'conjonctivite': [(200, 255, 255), (150, 200, 200), (100, 150, 150)], # Cyan
                'diarrhée': [(255, 200, 220), (200, 150, 170), (150, 100, 120)],   # Rose
                'céphalées': [(240, 240, 240), (180, 180, 180), (120, 120, 120)],  # Gris
                'dermatite': [(255, 240, 200), (200, 190, 150), (150, 140, 100)]   # Beige
            }
            
            # Sélectionner les couleurs
            colors = color_schemes.get('default', [(200, 200, 200), (150, 150, 150), (100, 100, 100)])
            for key in color_schemes.keys():
                if key in diagnostic:
                    colors = color_schemes[key]
                    break
            
            # Générer des patterns basés sur les données
            age = patient_data.get('age', 30)
            sexe = patient_data.get('sexe', 'M')
            confidence = patient_data.get('confidence', 0.8)
            
            # Pattern de base (cercles ou rectangles selon l'âge)
            if age < 30:
                # Jeunes: cercles
                for _ in range(15 + int(confidence * 10)):
                    x = random.randint(10, 246)
                    y = random.randint(10, 246)
                    radius = random.randint(5, 20)
                    color = colors[random.randint(0, len(colors)-1)]
                    draw.ellipse([x-radius, y-radius, x+radius, y+radius], fill=color)
            else:
                # Plus âgés: rectangles
                for _ in range(10 + int(confidence * 8)):
                    x1 = random.randint(10, 200)
                    y1 = random.randint(10, 200)
                    x2 = x1 + random.randint(10, 40)
                    y2 = y1 + random.randint(10, 40)
                    color = colors[random.randint(0, len(colors)-1)]
                    draw.rectangle([x1, y1, x2, y2], fill=color)
            
            # Ajouter du bruit basé sur le sexe
            if sexe == 'F':
                # Lignes courbes pour femmes
                for _ in range(5):
                    points = []
                    for i in range(0, 256, 20):
                        points.append((i, 128 + random.randint(-50, 50)))
                    if len(points) > 1:
                        for i in range(len(points)-1):
                            draw.line([points[i], points[i+1]], fill=colors[1], width=2)
            else:
                # Lignes droites pour hommes
                for _ in range(8):
                    x1 = random.randint(0, 256)
                    y1 = random.randint(0, 256)
                    x2 = random.randint(0, 256)
                    y2 = random.randint(0, 256)
                    draw.line([x1, y1, x2, y2], fill=colors[2], width=1)
            
            # Ajouter un pattern unique basé sur le hash
            hash_int = int(patient_data['hash'], 16) % 1000
            random.seed(hash_int)  # Pattern reproductible
            
            for _ in range(hash_int % 20):
                x = random.randint(0, 256)
                y = random.randint(0, 256)
                size = random.randint(2, 8)
                draw.ellipse([x-size, y-size, x+size, y+size], fill=(0, 0, 0))
            
            # Sauvegarder l'image
            img.save(output_path, 'PNG')
            return True
            
        except Exception as e:
            print(f"Erreur génération image: {e}")
            return False

    def create_zip_archive(self, source_folder, zip_path):
        """Crée une archive ZIP d'un dossier"""
        try:
            import zipfile
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(source_folder):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, source_folder)
                        zipf.write(file_path, arcname)
            
            print(f"✅ Archive ZIP créée: {os.path.basename(zip_path)}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur création ZIP: {e}")
            return False

    def add_derived_features(self, df):
        """Ajoute des features dérivées au dataset"""
        try:
            # Age groups
            df['age_group'] = pd.cut(df['age'], 
                                   bins=[0, 12, 18, 35, 50, 65, 100], 
                                   labels=['enfant', 'adolescent', 'jeune_adulte', 'adulte', 'senior', 'elderly'])
            
            # Nombre de symptômes
            df['num_symptoms'] = df['symptomes'].apply(lambda x: len(x.split(',')) if x else 0)
            
            # Complexité du diagnostic (longueur)
            df['diagnostic_complexity'] = df['diagnostic'].apply(len)
            
            # Diagnostic principal (premier mot)
            df['diagnostic_main'] = df['diagnostic'].apply(lambda x: x.split()[0] if x else 'unknown')
            
            return df
            
        except Exception as e:
            print(f"Erreur ajout features: {e}")
            return df
    
    def calculate_dataset_statistics(self, df):
        """Calcule les statistiques du dataset"""
        try:
            stats = {
                'total_records': len(df),
                'features_count': len(df.columns),
                'missing_values': df.isnull().sum().to_dict(),
                'age_distribution': df['age'].describe().to_dict() if 'age' in df.columns else {},
                'gender_distribution': df['sexe'].value_counts().to_dict() if 'sexe' in df.columns else {},
                'top_diagnostics': df['diagnostic'].value_counts().head(10).to_dict() if 'diagnostic' in df.columns else {},
                'date_range': {
                    'start': df['date_consultation'].min() if 'date_consultation' in df.columns else None,
                    'end': df['date_consultation'].max() if 'date_consultation' in df.columns else None
                }
            }
            
            return stats
            
        except Exception as e:
            print(f"Erreur calcul statistiques: {e}")
            return {}
    
    def create_text_embedding(self, extracted_data):
        """Crée un embedding à partir des données extraites"""
        try:
            # Vérifier que extracted_data est un dictionnaire
            if not isinstance(extracted_data, dict):
                extracted_data = {}
            
            # Traiter les patients extraits
            patients = extracted_data.get('patients', [])
            text_fields = []
            
            for patient in patients:
                if isinstance(patient, dict):
                    for key, value in patient.items():
                        if isinstance(value, str):
                            text_fields.append(value)
                        elif isinstance(value, list):
                            text_fields.extend([str(v) for v in value])
            
            combined_text = ' '.join(text_fields)
            
            # Dictionnaire de mots médicaux avec poids
            medical_vocab = {
                'paludisme': 1.0, 'malaria': 1.0, 'fièvre': 0.8,
                'gastrite': 1.0, 'diarrhée': 0.8, 'vomissement': 0.8,
                'pneumonie': 1.0, 'toux': 0.8, 'difficultés': 0.6,
                'hypertension': 1.0, 'tension': 0.8, 'pression': 0.6,
                'diabète': 1.0, 'sucre': 0.8, 'glycémie': 0.8,
                'céphalées': 1.0, 'migraine': 0.8, 'tête': 0.6
            }
            
            words = combined_text.lower().split()
            
            # Créer un vecteur de features simple
            embedding = []
            
            # Features: présence de termes médicaux
            for term, weight in medical_vocab.items():
                if term in words:
                    embedding.append(float(weight))
                else:
                    embedding.append(0.0)
            
            # Features additionnelles
            embedding.extend([
                float(len(patients)),  # Nombre de patients
                float(len(words)),  # Nombre de mots total
                float(len(set(words))),  # Vocabulaire unique
                float(len(combined_text)),  # Longueur du texte
                float(len([w for w in words if len(w) > 5]))  # Mots complexes
            ])
            
            return embedding
            
        except Exception as e:
            print(f"Erreur création embedding: {e}")
            return [0.0] * 25  # Embedding par défaut
    
    def get_season(self, month):
        """Détermine la saison au Cameroun"""
        if month in [12, 1, 2]:
            return 'saison_seche'
        elif month in [3, 4, 5]:
            return 'petite_saison_pluies'
        elif month in [6, 7, 8]:
            return 'grande_saison_pluies'
        else:
            return 'petite_saison_seche'
    
    def get_image_size(self, image_path):
        """Récupère la taille d'une image"""
        try:
            from PIL import Image
            with Image.open(image_path) as img:
                return img.size[0] * img.size[1]  # pixels
        except:
            return 0
    
    def export_for_ml_framework(self, dataset_id, framework='sklearn'):
        """Exporte un dataset pour un framework ML spécifique"""
        try:
            from models import Dataset
            dataset = Dataset.query.get(dataset_id)
            
            if not dataset or not os.path.exists(dataset.chemin_fichier):
                raise Exception("Dataset non trouvé")
            
            if framework == 'sklearn':
                return self.export_sklearn_format(dataset)
            else:
                raise Exception(f"Framework {framework} non supporté")
                
        except Exception as e:
            print(f"Erreur export ML: {e}")
            return {'success': False, 'error': str(e)}
    
    def export_sklearn_format(self, dataset):
        """Export pour scikit-learn"""
        try:
            df = pd.read_csv(dataset.chemin_fichier)
            
            # Préparer X et y
            target_column = 'diagnostic'
            if target_column in df.columns:
                X = df.drop([target_column, 'id'], axis=1, errors='ignore')
                y = df[target_column]
                
                # Encoder les variables catégorielles
                le = LabelEncoder()
                y_encoded = le.fit_transform(y)
                
                # Sauvegarder
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                sklearn_filename = f'sklearn_ready_{timestamp}.pkl'
                sklearn_filepath = os.path.join(self.export_folder, sklearn_filename)
                
                joblib.dump({
                    'X': X,
                    'y': y_encoded,
                    'label_encoder': le,
                    'feature_names': X.columns.tolist(),
                    'target_names': le.classes_.tolist()
                }, sklearn_filepath)
                
                return {
                    'success': True,
                    'file_path': sklearn_filepath,
                    'format': 'sklearn_pkl',
                    'features_count': len(X.columns),
                    'samples_count': len(X),
                    'classes_count': len(le.classes_)
                }
            else:
                raise Exception("Colonne target non trouvée")
                
        except Exception as e:
            return {'success': False, 'error': str(e)}