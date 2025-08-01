from database import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json
import hashlib

class User(db.Model):
    """Modèle Utilisateur"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    telephone = db.Column(db.String(20))
    centre_id = db.Column(db.Integer, db.ForeignKey('centres.id'))
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    derniere_connexion = db.Column(db.DateTime)
    
    # Relations
    centre = db.relationship('Centre', backref='utilisateurs')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'email': self.email,
            'telephone': self.telephone,
            'centre': self.centre.nom if self.centre else None,
            'is_admin': self.is_admin,
            'is_active': self.is_active,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }

class Centre(db.Model):
    """Modèle Centre de Santé"""
    __tablename__ = 'centres'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(200), nullable=False)
    adresse = db.Column(db.Text)
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    region = db.Column(db.String(50))
    ville = db.Column(db.String(100))
    type_centre = db.Column(db.String(50))  # Hôpital, Clinique, Centre de Santé
    is_active = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'adresse': self.adresse,
            'telephone': self.telephone,
            'email': self.email,
            'region': self.region,
            'ville': self.ville,
            'type_centre': self.type_centre,
            'is_active': self.is_active
        }

class Medecin(db.Model):
    """Modèle Médecin"""
    __tablename__ = 'medecins'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    specialite = db.Column(db.String(100))
    numero_ordre = db.Column(db.String(50), unique=True)
    centre_id = db.Column(db.Integer, db.ForeignKey('centres.id'), nullable=False)
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    is_active = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    centre = db.relationship('Centre', backref='medecins')
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'specialite': self.specialite,
            'numero_ordre': self.numero_ordre,
            'centre': self.centre.nom if self.centre else None,
            'telephone': self.telephone,
            'email': self.email,
            'is_active': self.is_active
        }

class Patient(db.Model):
    """Modèle Patient - Données extraites de l'OCR"""
    __tablename__ = 'patients'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Données personnelles chiffrées (supprimées après blockchain)
    nom_patient_encrypted = db.Column(db.Text)     # Chiffré, supprimé après blockchain
    telephone_encrypted = db.Column(db.Text)       # Chiffré, supprimé après blockchain
    
    # Données médicales (gardées jusqu'à validation blockchain)
    age = db.Column(db.Integer)
    sexe = db.Column(db.String(10))
    diagnostic = db.Column(db.Text, nullable=False)
    symptomes = db.Column(db.JSON)  # Liste des symptômes
    traitement = db.Column(db.Text)
    date_consultation = db.Column(db.DateTime, nullable=False)
    
    # Relations
    medecin_id = db.Column(db.Integer, db.ForeignKey('medecins.id'), nullable=False)
    centre_id = db.Column(db.Integer, db.ForeignKey('centres.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ocr_result_id = db.Column(db.Integer, db.ForeignKey('ocr_results.id'), nullable=False)
    
    # Statut blockchain
    blockchain_hash = db.Column(db.String(64), unique=True, index=True)
    is_in_blockchain = db.Column(db.Boolean, default=False)
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    medecin = db.relationship('Medecin', backref='patients')
    centre = db.relationship('Centre', backref='patients')
    user = db.relationship('User', backref='patients')
    ocr_result = db.relationship('OCRResult', backref='patients')
    
    def to_dict(self, include_encrypted=False):
        result = {
            'id': self.id,
            'age': self.age,
            'sexe': self.sexe,
            'diagnostic': self.diagnostic,
            'symptomes': self.symptomes,
            'traitement': self.traitement,
            'date_consultation': self.date_consultation.isoformat() if self.date_consultation else None,
            'medecin': self.medecin.nom if self.medecin else None,
            'centre': self.centre.nom if self.centre else None,
            'blockchain_hash': self.blockchain_hash,
            'is_in_blockchain': self.is_in_blockchain,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }
        
        # Inclure les données chiffrées si demandé (pour la blockchain)
        if include_encrypted:
            result.update({
                'nom_patient_encrypted': self.nom_patient_encrypted,
                'telephone_encrypted': self.telephone_encrypted
            })
        
        return result

class BlockchainTransaction(db.Model):
    """Modèle Transaction Blockchain - Pour les patients"""
    __tablename__ = 'blockchain_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    hash = db.Column(db.String(64), unique=True, nullable=False, index=True)
    previous_hash = db.Column(db.String(64), nullable=False)
    block_number = db.Column(db.Integer, nullable=False, index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    data = db.Column(db.JSON, nullable=False)  # Données du patient
    nonce = db.Column(db.Integer, default=0)
    difficulty = db.Column(db.Integer, default=4)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'))  # Référence patient
    is_verified = db.Column(db.Boolean, default=False)
    
    # Relations
    patient = db.relationship('Patient', backref=db.backref('blockchain_transaction', uselist=False))
    
    def calculate_hash(self):
        """Calcule le hash de la transaction"""
        block_string = f"{self.previous_hash}{self.block_number}{self.timestamp}{json.dumps(self.data, sort_keys=True)}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty):
        """Mine le bloc avec la difficulté spécifiée"""
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        print(f"Bloc miné: {self.hash}")
    
    def to_dict(self):
        return {
            'id': self.id,
            'hash': self.hash,
            'previous_hash': self.previous_hash,
            'block_number': self.block_number,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'data': self.data,
            'nonce': self.nonce,
            'difficulty': self.difficulty,
            'patient_id': self.patient_id,
            'is_verified': self.is_verified
        }

class Dataset(db.Model):
    """Modèle Dataset pour ML"""
    __tablename__ = 'datasets'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    type_dataset = db.Column(db.String(50), nullable=False)  # 'tabulaire', 'images', 'embeddings'
    taille = db.Column(db.Integer, default=0)  # Nombre d'enregistrements
    colonnes = db.Column(db.JSON)  # Liste des colonnes pour les datasets tabulaires
    statistiques = db.Column(db.JSON)  # Statistiques du dataset
    chemin_fichier = db.Column(db.String(500))  # Chemin vers le fichier exporté
    format_fichier = db.Column(db.String(20))  # csv, json, pickle
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_public = db.Column(db.Boolean, default=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    user = db.relationship('User', backref='datasets')
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'description': self.description,
            'type_dataset': self.type_dataset,
            'taille': self.taille,
            'colonnes': self.colonnes,
            'statistiques': self.statistiques,
            'format_fichier': self.format_fichier,
            'user': self.user.nom if self.user else None,
            'is_public': self.is_public,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None
        }

class OCRResult(db.Model):
    """Modèle Résultat OCR"""
    __tablename__ = 'ocr_results'
    
    id = db.Column(db.Integer, primary_key=True)
    image_path = db.Column(db.String(500), nullable=False)
    extracted_data = db.Column(db.JSON, nullable=False)  # Contient les patients extraits
    confidence = db.Column(db.Float, nullable=False)
    processing_time = db.Column(db.Float)  # Temps de traitement en secondes
    model_used = db.Column(db.String(100))  # Modèle TrOCR utilisé
    warnings = db.Column(db.JSON)  # Liste des avertissements
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_validated = db.Column(db.Boolean, default=False)  # Validation pour blockchain
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    user = db.relationship('User', backref='ocr_results')
    
    def to_dict(self):
        return {
            'id': self.id,
            'image_path': self.image_path,
            'extracted_data': self.extracted_data,
            'confidence': self.confidence,
            'processing_time': self.processing_time,
            'model_used': self.model_used,
            'warnings': self.warnings,
            'user': self.user.nom if self.user else None,
            'is_validated': self.is_validated,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }