import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class EncryptionService:
    """Service de chiffrement pour les données personnelles"""
    
    def __init__(self, password=None):
        """
        Initialise le service de chiffrement
        Args:
            password: Mot de passe pour générer la clé de chiffrement
        """
        if password is None:
            password = os.environ.get('ENCRYPTION_PASSWORD', 'healthchain_default_key_2025')
        
        self.password = password.encode()
        self.salt = os.environ.get('ENCRYPTION_SALT', 'healthchain_salt_2025').encode()
        self._fernet = None
        self._initialize_fernet()
    
    def _initialize_fernet(self):
        """Initialise l'objet Fernet pour le chiffrement"""
        try:
            # Dériver une clé à partir du mot de passe et du salt
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=self.salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.password))
            self._fernet = Fernet(key)
        except Exception as e:
            print(f"Erreur lors de l'initialisation du chiffrement: {e}")
            self._fernet = None
    
    def is_initialized(self):
        """Vérifie si le service de chiffrement est initialisé"""
        return self._fernet is not None
    
    def encrypt(self, data):
        """
        Chiffre une chaîne de caractères
        Args:
            data: Données à chiffrer (string)
        Returns:
            Données chiffrées encodées en base64 (string)
        """
        if not self._fernet or not data:
            return None
        
        try:
            # Convertir en bytes si nécessaire
            if isinstance(data, str):
                data = data.encode('utf-8')
            
            # Chiffrer les données
            encrypted_data = self._fernet.encrypt(data)
            
            # Encoder en base64 pour stockage en base de données
            return base64.b64encode(encrypted_data).decode('utf-8')
        
        except Exception as e:
            print(f"Erreur lors du chiffrement: {e}")
            return None
    
    def decrypt(self, encrypted_data):
        """
        Déchiffre des données
        Args:
            encrypted_data: Données chiffrées encodées en base64 (string)
        Returns:
            Données déchiffrées (string)
        """
        if not self._fernet or not encrypted_data:
            return None
        
        try:
            # Décoder depuis base64
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # Déchiffrer les données
            decrypted_data = self._fernet.decrypt(encrypted_bytes)
            
            # Convertir en string
            return decrypted_data.decode('utf-8')
        
        except Exception as e:
            print(f"Erreur lors du déchiffrement: {e}")
            return None
    
    def encrypt_dict(self, data_dict, fields_to_encrypt):
        """
        Chiffre des champs spécifiques d'un dictionnaire
        Args:
            data_dict: Dictionnaire contenant les données
            fields_to_encrypt: Liste des champs à chiffrer
        Returns:
            Dictionnaire avec les champs chiffrés
        """
        result = data_dict.copy()
        
        for field in fields_to_encrypt:
            if field in result and result[field]:
                encrypted_field = f"{field}_encrypted"
                result[encrypted_field] = self.encrypt(str(result[field]))
                # Supprimer le champ original non chiffré
                del result[field]
        
        return result
    
    def decrypt_dict(self, data_dict, fields_to_decrypt):
        """
        Déchiffre des champs spécifiques d'un dictionnaire
        Args:
            data_dict: Dictionnaire contenant les données chiffrées
            fields_to_decrypt: Liste des champs à déchiffrer
        Returns:
            Dictionnaire avec les champs déchiffrés
        """
        result = data_dict.copy()
        
        for field in fields_to_decrypt:
            encrypted_field = f"{field}_encrypted"
            if encrypted_field in result and result[encrypted_field]:
                result[field] = self.decrypt(result[encrypted_field])
        
        return result