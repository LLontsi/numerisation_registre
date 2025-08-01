import hashlib
import json
from datetime import datetime
from database import db
from models import BlockchainTransaction

class BlockchainService:
    """Service de gestion de la blockchain"""
    
    def __init__(self):
        self.difficulty = 4
        self.genesis_hash = "0000000000000000000000000000000000000000000000000000000000000000"
    
    def calculate_hash(self, block_data):
        """Calcule le hash d'un bloc"""
        block_string = json.dumps(block_data, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, block_data, difficulty=None):
        """Mine un bloc avec la difficulté spécifiée"""
        if difficulty is None:
            difficulty = self.difficulty
        
        nonce = 0
        target = "0" * difficulty
        
        while True:
            block_data['nonce'] = nonce
            hash_result = self.calculate_hash(block_data)
            
            if hash_result[:difficulty] == target:
                return hash_result, nonce
            
            nonce += 1
            
            # Limite de sécurité
            if nonce > 1000000:
                raise Exception("Mining timeout - difficulté trop élevée")
    
    def get_last_block(self):
        """Récupère le dernier bloc de la chaîne"""
        last_transaction = BlockchainTransaction.query.order_by(
            BlockchainTransaction.block_number.desc()
        ).first()
        
        if last_transaction:
            return {
                'hash': last_transaction.hash,
                'block_number': last_transaction.block_number
            }
        else:
            # Bloc genesis
            return {
                'hash': self.genesis_hash,
                'block_number': 0
            }
    
    def create_transaction(self, registre_data):
        """Crée une nouvelle transaction blockchain"""
        try:
            # Récupérer le dernier bloc
            last_block = self.get_last_block()
            
            # Préparer les données du bloc
            block_data = {
                'previous_hash': last_block['hash'],
                'block_number': last_block['block_number'] + 1,
                'timestamp': datetime.utcnow().isoformat(),
                'data': registre_data,
                'difficulty': self.difficulty
            }
            
            print(f"🔄 Mining bloc #{block_data['block_number']}...")
            
            # Miner le bloc
            hash_result, nonce = self.mine_block(block_data)
            
            # Ajouter le hash et nonce au résultat
            transaction = {
                'hash': hash_result,
                'previous_hash': block_data['previous_hash'],
                'block_number': block_data['block_number'],
                'timestamp': block_data['timestamp'],
                'data': block_data['data'],
                'nonce': nonce,
                'difficulty': self.difficulty
            }
            
            print(f"✅ Bloc #{block_data['block_number']} miné: {hash_result}")
            
            return transaction
            
        except Exception as e:
            print(f"❌ Erreur lors de la création de la transaction: {e}")
            raise
    
    def verify_transaction(self, transaction_data):
        """Vérifie l'intégrité d'une transaction"""
        try:
            # Recalculer le hash
            block_data = {
                'previous_hash': transaction_data['previous_hash'],
                'block_number': transaction_data['block_number'],
                'timestamp': transaction_data['timestamp'],
                'data': transaction_data['data'],
                'nonce': transaction_data['nonce'],
                'difficulty': transaction_data['difficulty']
            }
            
            calculated_hash = self.calculate_hash(block_data)
            
            # Vérifier que le hash correspond
            if calculated_hash != transaction_data['hash']:
                return False
            
            # Vérifier la difficulté
            target = "0" * transaction_data['difficulty']
            if calculated_hash[:transaction_data['difficulty']] != target:
                return False
            
            return True
            
        except Exception as e:
            print(f"Erreur lors de la vérification: {e}")
            return False
    
    def verify_chain_integrity(self):
        """Vérifie l'intégrité de toute la chaîne"""
        try:
            transactions = BlockchainTransaction.query.order_by(
                BlockchainTransaction.block_number.asc()
            ).all()
            
            for i, transaction in enumerate(transactions):
                # Vérifier la transaction
                if not self.verify_transaction(transaction.to_dict()):
                    return False, f"Transaction invalide au bloc {transaction.block_number}"
                
                # Vérifier le chaînage
                if i > 0:
                    previous_tx = transactions[i-1]
                    if transaction.previous_hash != previous_tx.hash:
                        return False, f"Chaînage rompu au bloc {transaction.block_number}"
            
            return True, "Chaîne intègre"
            
        except Exception as e:
            return False, f"Erreur lors de la vérification: {e}"
    
    def get_blockchain_stats(self):
        """Statistiques de la blockchain"""
        try:
            total_blocks = BlockchainTransaction.query.count()
            verified_blocks = BlockchainTransaction.query.filter_by(is_verified=True).count()
            
            if total_blocks > 0:
                latest_block = BlockchainTransaction.query.order_by(
                    BlockchainTransaction.block_number.desc()
                ).first()
                
                return {
                    'total_blocks': total_blocks,
                    'verified_blocks': verified_blocks,
                    'integrity_rate': round((verified_blocks / total_blocks) * 100, 2),
                    'latest_block_number': latest_block.block_number,
                    'latest_block_hash': latest_block.hash,
                    'chain_length': latest_block.block_number + 1
                }
            else:
                return {
                    'total_blocks': 0,
                    'verified_blocks': 0,
                    'integrity_rate': 0,
                    'latest_block_number': 0,
                    'latest_block_hash': self.genesis_hash,
                    'chain_length': 0
                }
                
        except Exception as e:
            print(f"Erreur stats blockchain: {e}")
            return {}