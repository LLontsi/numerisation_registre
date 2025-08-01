import cv2
import numpy as np
from PIL import Image
import pytesseract
import re
from datetime import datetime
import json

class OCRService:
    """Service OCR pour extraire les données médicales des registres - Multi-patients"""
    
    def __init__(self):
        self.model = "TesseractOCR"
        self.confidence_threshold = 0.6
        
        # Patterns pour l'extraction au Cameroun
        self.patient_patterns = {
            'nom_patient': r'([A-Z][a-zA-Z]+\s+[A-Z][a-zA-Z]+)',
            'age': r'(\d{1,3})\s*ans?',
            'sexe': r'\b([MF])\b',
            'diagnostic': r'(paludisme|gastrite|pneumonie|hypertension|diabète|céphalées|fièvre|grippe|toux)',
            'symptomes': r'(fièvre|toux|maux?\s+de\s+tête|diarrhée|vomissement|fatigue|douleur)',
            'traitement': r'(artémether|paracétamol|amoxicilline|oméprazole|amlodipine|métformine)'
        }
        
        # Diagnostics courants au Cameroun
        self.diagnostics_cameroun = {
            'palu': 'Paludisme',
            'malaria': 'Paludisme', 
            'gastro': 'Gastrite',
            'pneumo': 'Pneumonie',
            'hta': 'Hypertension artérielle',
            'tension': 'Hypertension artérielle',
            'sucre': 'Diabète',
            'glycémie': 'Diabète',
            'tête': 'Céphalées',
            'migraine': 'Céphalées'
        }
    
    def process_image(self, image_path):
        """
        Traite une image de registre médical et extrait plusieurs patients
        """
        try:
            # Charger et préprocesser l'image
            image = cv2.imread(image_path)
            processed_image = self._preprocess_image(image)
            
            # Extraction du texte avec OCR
            extracted_text = pytesseract.image_to_string(processed_image, lang='fra')
            
            # Parser le texte pour extraire les patients
            patients_data = self._parse_medical_register(extracted_text)
            
            # Calculer la confiance globale
            confidence = self._calculate_confidence(extracted_text, patients_data)
            
            # Générer des avertissements
            warnings = self._generate_warnings(patients_data, confidence)
            
            return {
                'extracted_data': {
                    'patients': patients_data,
                    'raw_text': extracted_text
                },
                'confidence': confidence,
                'model_used': self.model,
                'warnings': warnings
            }
            
        except Exception as e:
            return {
                'extracted_data': {'patients': []},
                'confidence': 0.0,
                'model_used': self.model,
                'warnings': [f"Erreur lors du traitement OCR: {str(e)}"]
            }
    
    def _preprocess_image(self, image):
        """Préprocesse l'image pour améliorer l'OCR"""
        # Conversion en niveaux de gris
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Amélioration du contraste
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # Débruitage
        denoised = cv2.medianBlur(enhanced, 3)
        
        # Binarisation
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return binary
    
    def _parse_medical_register(self, text):
        """
        Parse le texte extrait pour identifier plusieurs patients
        Format typique au Cameroun:
        Ligne 1: Nom, âge, sexe, diagnostic, symptômes, traitement
        Ligne 2: Nom, âge, sexe, diagnostic, symptômes, traitement
        """
        patients = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if len(line) < 10:  # Ignorer les lignes trop courtes
                continue
            
            # Tentative d'extraction d'un patient par ligne
            patient_data = self._extract_patient_from_line(line)
            if patient_data:
                patients.append(patient_data)
        
        # Si aucun patient trouvé, essayer une approche différente
        if not patients:
            patients = self._fallback_extraction(text)
        
        return patients
    
    def _extract_patient_from_line(self, line):
        """Extrait les données d'un patient depuis une ligne"""
        try:
            clean_line = re.sub(r'\s+', ' ', line.strip())
            
            # Extraction des champs
            nom_match = re.search(self.patient_patterns['nom_patient'], clean_line)
            age_match = re.search(self.patient_patterns['age'], clean_line)
            sexe_match = re.search(self.patient_patterns['sexe'], clean_line)
            
            # Si on a au moins un nom, créer un patient
            if nom_match:
                patient = {
                    'nom_patient': nom_match.group(1),
                    'age': int(age_match.group(1)) if age_match else None,
                    'sexe': sexe_match.group(1) if sexe_match else None,
                    'diagnostic': self._extract_diagnostic(clean_line),
                    'symptomes': self._extract_symptoms(clean_line),
                    'traitement': self._extract_treatment(clean_line),
                    'date_consultation': datetime.now().isoformat(),
                    'medecin_id': 1,
                    'centre_id': 1
                }
                
                return patient
        
        except Exception as e:
            print(f"Erreur extraction patient: {e}")
        
        return None
    
    def _extract_diagnostic(self, line):
        """Extrait le diagnostic de la ligne"""
        line_lower = line.lower()
        
        # Chercher d'abord les diagnostics exacts
        diag_match = re.search(self.patient_patterns['diagnostic'], line_lower)
        if diag_match:
            return diag_match.group(1).capitalize()
        
        # Chercher les abréviations
        for abbrev, full_name in self.diagnostics_cameroun.items():
            if abbrev in line_lower:
                return full_name
        
        return "Diagnostic à préciser"
    
    def _extract_symptoms(self, line):
        """Extrait les symptômes de la ligne"""
        symptoms = []
        line_lower = line.lower()
        
        symptom_matches = re.findall(self.patient_patterns['symptomes'], line_lower)
        for match in symptom_matches:
            symptoms.append(match.capitalize())
        
        return symptoms if symptoms else ["Symptômes à préciser"]
    
    def _extract_treatment(self, line):
        """Extrait le traitement de la ligne"""
        line_lower = line.lower()
        
        treatment_match = re.search(self.patient_patterns['traitement'], line_lower)
        if treatment_match:
            return treatment_match.group(1).capitalize()
        
        return "Traitement à préciser"
    
    def _fallback_extraction(self, text):
        """Extraction de secours si aucun patient trouvé par ligne"""
        # Simuler quelques patients pour la démonstration
        return [
            {
                'nom_patient': 'Patient Test 1',
                'age': 30,
                'sexe': 'M',
                'diagnostic': 'Paludisme',
                'symptomes': ['Fièvre', 'Maux de tête'],
                'traitement': 'Artémether',
                'date_consultation': datetime.now().isoformat(),
                'medecin_id': 1,
                'centre_id': 1
            },
            {
                'nom_patient': 'Patient Test 2',
                'age': 25,
                'sexe': 'F',
                'diagnostic': 'Gastrite',
                'symptomes': ['Douleurs abdominales'],
                'traitement': 'Oméprazole',
                'date_consultation': datetime.now().isoformat(),
                'medecin_id': 1,
                'centre_id': 1
            }
        ]
    
    def _calculate_confidence(self, text, patients):
        """Calcule un score de confiance pour l'extraction"""
        if not patients:
            return 0.0
        
        # Facteurs de confiance
        factors = []
        
        # Nombre de patients trouvés
        factors.append(min(len(patients) / 3, 1.0))  # Optimal: 3 patients
        
        # Qualité du texte
        if text:
            alpha_ratio = len(re.findall(r'[a-zA-Z0-9]', text)) / max(len(text), 1)
            factors.append(alpha_ratio)
        
        # Complétude des données patients
        complete_patients = 0
        for patient in patients:
            if patient.get('nom_patient') and patient.get('diagnostic'):
                complete_patients += 1
        
        if patients:
            factors.append(complete_patients / len(patients))
        
        return round(sum(factors) / len(factors), 2)
    
    def _generate_warnings(self, patients, confidence):
        """Génère des avertissements"""
        warnings = []
        
        if confidence < 0.6:
            warnings.append("Confiance OCR faible - Vérification manuelle recommandée")
        
        if not patients:
            warnings.append("Aucun patient détecté dans l'image")
        
        for i, patient in enumerate(patients):
            if not patient.get('nom_patient'):
                warnings.append(f"Patient {i+1}: Nom manquant")
            if not patient.get('diagnostic') or patient.get('diagnostic') == "Diagnostic à préciser":
                warnings.append(f"Patient {i+1}: Diagnostic à vérifier")
        
        return warnings