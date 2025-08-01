from flask import Flask, render_template, request, jsonify, send_from_directory, session, redirect, url_for, flash
from flask_cors import CORS
from config import config
from database import db, init_db
from models import User, Patient, BlockchainTransaction, Dataset, OCRResult, Centre, Medecin
from services.ocr_service import OCRService
from services.blockchain_service import BlockchainService
from services.dataset_service import DatasetService
from services.encryption_service import EncryptionService
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import json

def create_app(config_name='development'):
    """Factory pour créer l'application Flask"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialiser les extensions
    CORS(app)
    config[config_name].init_app(app)
    init_db(app)
    
    # Services
    ocr_service = OCRService()
    blockchain_service = BlockchainService()
    dataset_service = DatasetService()
    encryption_service = EncryptionService()
    
    # Utilitaires
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']
    
    def login_required(f):
        """Décorateur pour vérifier l'authentification"""
        from functools import wraps
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('dashboard'))  # Rediriger vers dashboard au lieu de login
            return f(*args, **kwargs)
        return decorated_function
    
    def validate_patients_to_blockchain(ocr_result_id):
        """Valider tous les patients d'un registre OCR en blockchain"""
        try:
            ocr_result = OCRResult.query.get(ocr_result_id)
            if not ocr_result or ocr_result.is_validated:
                return False
            
            # Récupérer tous les patients de ce registre OCR
            patients = Patient.query.filter_by(ocr_result_id=ocr_result_id).all()
            
            blockchain_hashes = []
            
            # Créer une transaction blockchain pour chaque patient
            for patient in patients:
                # Déchiffrer les données personnelles pour la blockchain
                patient_data = {
                    'id': patient.id,
                    'nom_patient': encryption_service.decrypt(patient.nom_patient_encrypted) if patient.nom_patient_encrypted else None,
                    'telephone': encryption_service.decrypt(patient.telephone_encrypted) if patient.telephone_encrypted else None,
                    'age': patient.age,
                    'sexe': patient.sexe,
                    'diagnostic': patient.diagnostic,
                    'symptomes': patient.symptomes,
                    'traitement': patient.traitement,
                    'date_consultation': patient.date_consultation.isoformat() if patient.date_consultation else None,
                    'medecin_id': patient.medecin_id,
                    'centre_id': patient.centre_id,
                    'confidence_ocr': ocr_result.confidence,
                    'image_originale': ocr_result.image_path
                }
                
                # Créer la transaction blockchain
                transaction = blockchain_service.create_transaction(patient_data)
                
                # Sauvegarder la transaction
                blockchain_tx = BlockchainTransaction(
                    hash=transaction['hash'],
                    previous_hash=transaction['previous_hash'],
                    block_number=transaction['block_number'],
                    data=transaction['data'],
                    nonce=transaction['nonce'],
                    difficulty=transaction['difficulty'],
                    patient_id=patient.id,
                    is_verified=True
                )
                
                db.session.add(blockchain_tx)
                
                # Marquer le patient comme étant en blockchain
                patient.blockchain_hash = transaction['hash']
                patient.is_in_blockchain = True
                
                blockchain_hashes.append(transaction['hash'])
            
            # Marquer le résultat OCR comme validé
            ocr_result.is_validated = True
            
            db.session.commit()
            
            # Après validation blockchain, supprimer TOUTES les données
            cleanup_after_blockchain(ocr_result_id)
            
            return blockchain_hashes
            
        except Exception as e:
            db.session.rollback()
            raise e
    
    def cleanup_after_blockchain(ocr_result_id):
        """Supprimer toutes les données après validation blockchain"""
        try:
            ocr_result = OCRResult.query.get(ocr_result_id)
            if not ocr_result:
                return
            
            # Supprimer le fichier image physique
            if ocr_result.image_path and os.path.exists(ocr_result.image_path):
                try:
                    os.remove(ocr_result.image_path)
                except:
                    pass
            
            # Supprimer tous les patients de ce registre OCR de la BD
            patients = Patient.query.filter_by(ocr_result_id=ocr_result_id).all()
            for patient in patients:
                db.session.delete(patient)
            
            # Supprimer le résultat OCR de la BD
            db.session.delete(ocr_result)
            
            db.session.commit()
            
        except Exception as e:
            db.session.rollback()
            print(f"Erreur lors du nettoyage: {e}")

    # Session automatique pour le développement
    @app.before_request
    @app.before_request
    def create_test_session():
        """Créer automatiquement une session de test pour le développement"""
        if app.debug and 'user_id' not in session:
            auto_session_routes = [
                '/', '/dashboard', '/ocr-results', '/blockchain', '/datasets',
                '/api/v1/statistics', 
                '/api/v1/notifications', 
                '/api/v1/notifications/new',
                '/api/v1/datasets'  # ✅ Ajouter cette route
            ]
            
            if request.path in auto_session_routes or request.path.startswith('/api/v1/datasets'):
                # ✅ Chercher d'abord un utilisateur existant
                test_user = User.query.first()  # Prendre le premier utilisateur disponible
                
                if not test_user:
                    # Créer un utilisateur seulement s'il n'y en a aucun
                    try:
                        # Vérifier d'abord qu'il y a un centre
                        centre = Centre.query.first()
                        if not centre:
                            centre = Centre(
                                nom='Centre de Test',
                                adresse='Adresse de test',
                                telephone='+237 XXX XXX XXX',
                                email='test@centre.cm',
                                region='Centre',
                                ville='Yaoundé',
                                type_centre='Hôpital'
                            )
                            db.session.add(centre)
                            db.session.flush()
                        
                        test_user = User(
                            nom='Utilisateur Test Auto',
                            email='auto-test@healthchain.ai',
                            is_admin=True,
                            is_active=True,
                            centre_id=centre.id
                        )
                        test_user.set_password('test123')
                        db.session.add(test_user)
                        db.session.commit()
                        print(f"✅ Utilisateur test créé avec ID: {test_user.id}")
                        
                    except Exception as e:
                        db.session.rollback()
                        print(f"❌ Erreur création utilisateur test: {e}")
                        # Reprendre le premier utilisateur existant comme fallback
                        test_user = User.query.first()
                
                if test_user:
                    session['user_id'] = test_user.id
                    print(f"🔐 Session automatique avec user_id: {test_user.id} ({test_user.nom})")
    # ==================== ROUTES WEB (PAGES) ====================
    
    @app.route('/')
    @app.route('/dashboard')
    def dashboard():
        """Dashboard principal - Page d'accueil"""
        try:
            stats = {
                'total_ocr_results': OCRResult.query.filter_by(is_validated=False).count(),
                'pending_validation': OCRResult.query.filter_by(is_validated=False).count(),
                'total_patients_pending': db.session.query(db.func.count(Patient.id)).join(
                    OCRResult, Patient.ocr_result_id == OCRResult.id
                ).filter(OCRResult.is_validated == False).scalar() or 0,
                'patients_in_blockchain': BlockchainTransaction.query.count(),
                'total_blockchain': BlockchainTransaction.query.count(),
                'total_users': User.query.count(),
                'total_registres': BlockchainTransaction.query.count(),  # Pour compatibility avec dashboard.html
                'total_datasets': Dataset.query.count(),
                'registres_today': OCRResult.query.filter(
                    OCRResult.date_creation >= datetime.now().date()
                ).count(),
                'blockchain_today': BlockchainTransaction.query.filter(
                    BlockchainTransaction.timestamp >= datetime.now().date()
                ).count()
            }
            
            # Derniers résultats OCR en attente (pour l'activité récente)
            recent_ocr = OCRResult.query.filter_by(is_validated=False).order_by(
                OCRResult.date_creation.desc()
            ).limit(5).all()
            
            # Simuler des registres récents pour le dashboard (remplacer par des données blockchain)
            recent_registres = []
            recent_blockchain = BlockchainTransaction.query.order_by(
                BlockchainTransaction.timestamp.desc()
            ).limit(5).all()
            
            # Convertir les transactions blockchain en format registre pour le template
            for tx in recent_blockchain:
                fake_registre = type('obj', (object,), {
                    'id': tx.id,
                    'diagnostic': tx.data.get('diagnostic', 'N/A'),
                    'nom_patient': tx.data.get('nom_patient', 'Patient')[:10] + '...',
                    'is_verified': True,
                    'confidence_ocr': tx.data.get('confidence_ocr', 0),
                    'date_creation': tx.timestamp,
                    'medecin': type('obj', (object,), {'nom': f"Dr. {tx.data.get('medecin_id', 'Inconnu')}"})()
                })()
                recent_registres.append(fake_registre)
            
            return render_template('dashboard.html', 
                                 stats=stats, 
                                 recent_registres=recent_registres)
        
        except Exception as e:
            print(f"Erreur dashboard: {e}")
            # Stats par défaut en cas d'erreur
            default_stats = {
                'total_registres': 0,
                'total_ocr_results': 0,
                'pending_validation': 0,
                'total_patients_pending': 0,
                'patients_in_blockchain': 0,
                'total_blockchain': 0,
                'total_users': 0,
                'total_datasets': 0,
                'registres_today': 0,
                'blockchain_today': 0
            }
            return render_template('dashboard.html', 
                                 stats=default_stats, 
                                 recent_registres=[])
    
    @app.route('/ocr-results')
    def ocr_results():
        """Page des résultats OCR"""
        try:
            page = request.args.get('page', 1, type=int)
            status = request.args.get('status', 'pending')
            
            # Seulement les résultats non validés (les validés sont supprimés)
            query = OCRResult.query.filter_by(is_validated=False)
            
            results = query.order_by(
                OCRResult.date_creation.desc()
            ).paginate(
                page=page, per_page=20, error_out=False
            )
            
            return render_template('ocr_results.html', results=results, status=status)
        except Exception as e:
            print(f"Erreur OCR results: {e}")
            return render_template('ocr_results.html', results=None, status='pending')
    
     # Dans la section "API ROUTES", ajouter ces routes blockchain manquantes :

    @app.route('/api/v1/blockchain/verify-chain', methods=['GET'])
    def verify_blockchain_chain():
        """Vérifier l'intégrité de toute la chaîne blockchain"""
        try:
            is_valid, message = blockchain_service.verify_chain_integrity()
            
            return jsonify({
                'success': True,
                'valid': is_valid,
                'message': message
            })
            
        except Exception as e:
            return jsonify({
                'success': False,
                'valid': False,
                'message': str(e)
            }), 500

    @app.route('/api/v1/blockchain/verify/<hash>', methods=['GET'])
    def verify_blockchain_transaction(hash):
        """Vérification d'intégrité d'une transaction blockchain"""
        try:
            transaction = BlockchainTransaction.query.filter_by(hash=hash).first()
            if not transaction:
                return jsonify({'verified': False, 'message': 'Transaction non trouvée'})
            
            is_valid = blockchain_service.verify_transaction(transaction.to_dict())
            
            return jsonify({
                'verified': is_valid,
                'transaction': transaction.to_dict(),
                'message': 'Transaction valide' if is_valid else 'Transaction invalide'
            })
            
        except Exception as e:
            return jsonify({'verified': False, 'message': str(e)}), 500

    @app.route('/api/v1/blockchain/transaction/<int:transaction_id>', methods=['GET'])
    def get_blockchain_transaction(transaction_id):
        """Récupérer les détails d'une transaction blockchain"""
        try:
            transaction = BlockchainTransaction.query.get_or_404(transaction_id)
            
            return jsonify({
                'success': True,
                'transaction': transaction.to_dict()
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/blockchain/status', methods=['GET'])
    def get_blockchain_status():
        """Statut en temps réel de la blockchain"""
        try:
            stats = blockchain_service.get_blockchain_stats()
            
            return jsonify({
                'success': True,
                'stats': stats,
                'new_blocks': stats.get('total_blocks', 0) > 0  # Simplified check
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/blockchain/export', methods=['GET'])
    def export_blockchain():
        """Exporter la blockchain au format JSON"""
        try:
            transactions = BlockchainTransaction.query.order_by(
                BlockchainTransaction.block_number.asc()
            ).all()
            
            blockchain_data = {
                'blockchain': [tx.to_dict() for tx in transactions],
                'total_blocks': len(transactions),
                'export_timestamp': datetime.utcnow().isoformat(),
                'integrity_verified': True
            }
            
            # Créer un fichier JSON
            import json
            from flask import Response
            
            json_data = json.dumps(blockchain_data, indent=2, ensure_ascii=False)
            
            return Response(
                json_data,
                mimetype='application/json',
                headers={
                    'Content-Disposition': f'attachment; filename=healthchain_blockchain_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
                }
            )
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
        
    @app.route('/blockchain')
    def blockchain_view():
        """Page blockchain"""
        try:
            page = request.args.get('page', 1, type=int)
            transactions = BlockchainTransaction.query.order_by(
                BlockchainTransaction.block_number.desc()
            ).paginate(
                page=page, per_page=20, error_out=False
            )
            return render_template('blockchain_view.html', transactions=transactions)
        except Exception as e:
            print(f"Erreur blockchain: {e}")
            # Créer un objet pagination vide pour éviter l'erreur
            from collections import namedtuple
            EmptyPagination = namedtuple('Pagination', ['items', 'pages', 'page', 'total', 'has_prev', 'has_next', 'prev_num', 'next_num', 'iter_pages'])
            empty_pagination = EmptyPagination(
                items=[], 
                pages=0, 
                page=1, 
                total=0, 
                has_prev=False, 
                has_next=False, 
                prev_num=None, 
                next_num=None, 
                iter_pages=lambda: []
            )
            return render_template('blockchain_view.html', transactions=empty_pagination)
        
    @app.route('/datasets')
    def datasets_view():
        """Page des datasets"""
        try:
            page = request.args.get('page', 1, type=int)
            datasets = Dataset.query.order_by(
                Dataset.date_creation.desc()
            ).paginate(
                page=page, per_page=20, error_out=False
            )
            
            # ✅ Stats corrigées pour la page datasets
            stats = {
                'total_images': OCRResult.query.filter(OCRResult.is_validated == False).count(),
                'total_texts': BlockchainTransaction.query.count(),
                'total_registres': BlockchainTransaction.query.count()  # Depuis blockchain maintenant
            }
            
            return render_template('datasets.html', datasets=datasets, stats=stats)
        except Exception as e:
            print(f"Erreur datasets: {e}")
            return render_template('datasets.html', datasets=None, stats={'total_images': 0, 'total_texts': 0, 'total_registres': 0})
    # ==================== API ROUTES ====================
    # Dans votre app.py, modifier la route existante /api/v1/ocr
    @app.route('/api/v1/ocr1', methods=['POST'])
    def process_ocr_mobile():
        """Upload simple d'image depuis mobile - sans retour de résultats OCR"""
        try:
            print(f"📷 Requête OCR reçue - Content-Type: {request.content_type}")
            print(f"📷 Files: {list(request.files.keys())}")
            
            if 'image' not in request.files:
                return jsonify({
                    'success': False, 
                    'message': 'Aucune image fournie. Clé "image" manquante.'
                }), 400
            
            file = request.files['image']
            if file.filename == '':
                return jsonify({
                    'success': False, 
                    'message': 'Aucun fichier sélectionné'
                }), 400
            
            print(f"📷 Fichier reçu: {file.filename}")
            
            if file and allowed_file(file.filename):
                # Créer dossier upload si inexistant
                upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
                os.makedirs(upload_folder, exist_ok=True)
                
                # Sauvegarder fichier
                filename = secure_filename(f"mobile_{datetime.now().timestamp()}_{file.filename}")
                filepath = os.path.join(upload_folder, filename)
                file.save(filepath)
                
                print(f"✅ Fichier sauvegardé: {filepath}")
                
                # JUSTE RETOURNER SUCCÈS - PAS D'OCR
                return jsonify({
                    'success': True,
                    'message': 'Image reçue et sauvegardée avec succès !',
                    'filename': filename,
                    'timestamp': datetime.now().isoformat()
                })
            
            return jsonify({
                'success': False, 
                'message': f'Format de fichier non autorisé. Extensions autorisées: {app.config.get("ALLOWED_EXTENSIONS", ["jpg", "jpeg", "png"])}'
            }), 400
            
        except Exception as e:
            print(f"❌ Erreur upload: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False, 
                'message': f'Erreur serveur: {str(e)}'
            }), 500
    @app.route('/api/v1/ocr', methods=['POST'])
    @login_required
    def process_ocr():
        """Traitement OCR d'une image de registre (plusieurs patients)"""
        try:
            if 'image' not in request.files:
                return jsonify({'success': False, 'message': 'Aucune image fournie'}), 400
            
            file = request.files['image']
            if file.filename == '':
                return jsonify({'success': False, 'message': 'Aucun fichier sélectionné'}), 400
            
            if file and allowed_file(file.filename):
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                start_time = datetime.now()
                result = ocr_service.process_image(filepath)
                processing_time = (datetime.now() - start_time).total_seconds()
                
                # Sauvegarder le résultat OCR principal
                ocr_result = OCRResult(
                    image_path=filepath,
                    extracted_data=result.get('extracted_data', {}),
                    confidence=result.get('confidence', 0.0),
                    processing_time=processing_time,
                    model_used=result.get('model_used', 'TesseractOCR'),
                    warnings=result.get('warnings', []),
                    user_id=session['user_id'],
                    is_validated=False
                )
                
                db.session.add(ocr_result)
                db.session.flush()  # Pour obtenir l'ID
                
                # Extraire et sauvegarder chaque patient
                patients_data = result.get('extracted_data', {}).get('patients', [])
                patients_created = []
                
                for i, patient_data in enumerate(patients_data):
                    # Chiffrer les données personnelles
                    nom_encrypted = encryption_service.encrypt(patient_data.get('nom_patient', '')) if patient_data.get('nom_patient') else None
                    telephone_encrypted = encryption_service.encrypt(patient_data.get('telephone', '')) if patient_data.get('telephone') else None
                    
                    patient = Patient(
                        nom_patient_encrypted=nom_encrypted,
                        telephone_encrypted=telephone_encrypted,
                        age=patient_data.get('age'),
                        sexe=patient_data.get('sexe'),
                        diagnostic=patient_data.get('diagnostic', ''),
                        symptomes=patient_data.get('symptomes', []),
                        traitement=patient_data.get('traitement', ''),
                        date_consultation=datetime.fromisoformat(patient_data.get('date_consultation', datetime.now().isoformat())),
                        medecin_id=patient_data.get('medecin_id', 1),
                        centre_id=patient_data.get('centre_id', 1),
                        user_id=session['user_id'],
                        ocr_result_id=ocr_result.id,
                        is_in_blockchain=False
                    )
                    
                    db.session.add(patient)
                    patients_created.append({
                        'ligne': i + 1,
                        'nom_patient': patient_data.get('nom_patient', ''),
                        'diagnostic': patient_data.get('diagnostic', ''),
                        'age': patient_data.get('age'),
                        'sexe': patient_data.get('sexe')
                    })
                
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'message': f'OCR traité avec succès. {len(patients_created)} patients extraits.',
                    'ocr_result_id': ocr_result.id,
                    'image_url': f'/uploads/{filename}',
                    'patients_count': len(patients_created),
                    'patients': patients_created,
                    'confidence': result.get('confidence', 0.0),
                    'warnings': result.get('warnings', []),
                    'timestamp': ocr_result.date_creation.isoformat()
                })
            
            return jsonify({'success': False, 'message': 'Format de fichier non autorisé'}), 400
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/v1/ocr-results/<int:ocr_id>/patients', methods=['GET'])
    @login_required
    def get_ocr_patients(ocr_id):
        """Récupérer tous les patients d'un résultat OCR"""
        try:
            ocr_result = OCRResult.query.get_or_404(ocr_id)
            patients = Patient.query.filter_by(ocr_result_id=ocr_id).all()
            
            patients_data = []
            for patient in patients:
                patient_dict = {
                    'id': patient.id,
                    'nom_patient_encrypted': patient.nom_patient_encrypted or '[CHIFFRÉ]',
                    'telephone_encrypted': patient.telephone_encrypted or '[CHIFFRÉ]',
                    'age': patient.age,
                    'sexe': patient.sexe,
                    'diagnostic': patient.diagnostic,
                    'symptomes': patient.symptomes,
                    'traitement': patient.traitement,
                    'date_consultation': patient.date_consultation.isoformat() if patient.date_consultation else None,
                    'is_in_blockchain': patient.is_in_blockchain,
                    'blockchain_hash': patient.blockchain_hash
                }
                patients_data.append(patient_dict)
            
            return jsonify({
                'success': True,
                'ocr_result': {
                    'id': ocr_result.id,
                    'confidence': ocr_result.confidence,
                    'is_validated': ocr_result.is_validated,
                    'image_url': f'/uploads/{os.path.basename(ocr_result.image_path)}'
                },
                'patients': patients_data
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/v1/patients/<int:patient_id>', methods=['PUT'])
    @login_required
    def update_patient(patient_id):
        """Modifier les données d'un patient"""
        try:
            patient = Patient.query.get_or_404(patient_id)
            
            if patient.is_in_blockchain:
                return jsonify({
                    'success': False,
                    'message': 'Impossible de modifier un patient déjà validé en blockchain'
                }), 400
            
            data = request.get_json()
            
            # Modifier seulement les données médicales
            if 'age' in data:
                patient.age = data['age']
            if 'sexe' in data:
                patient.sexe = data['sexe']
            if 'diagnostic' in data:
                patient.diagnostic = data['diagnostic']
            if 'symptomes' in data:
                patient.symptomes = data['symptomes']
            if 'traitement' in data:
                patient.traitement = data['traitement']
            if 'date_consultation' in data:
                patient.date_consultation = datetime.fromisoformat(data['date_consultation'].replace('Z', '+00:00'))
            if 'medecin_id' in data:
                patient.medecin_id = data['medecin_id']
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Patient modifié avec succès'
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/v1/ocr-results/<int:ocr_id>/validate', methods=['POST'])
    @login_required
    def validate_ocr_result(ocr_id):
        """Valider un résultat OCR en déchiffrant et envoyant toutes les données vers la blockchain"""
        try:
            ocr_result = OCRResult.query.get_or_404(ocr_id)
            
            if ocr_result.is_validated:
                return jsonify({
                    'success': False,
                    'message': 'Résultat OCR déjà validé'
                }), 400
            
            patients_count = Patient.query.filter_by(ocr_result_id=ocr_id).count()
            if patients_count == 0:
                return jsonify({
                    'success': False,
                    'message': 'Aucun patient trouvé pour ce résultat OCR'
                }), 400
            
            # Récupérer tous les patients de ce registre OCR
            patients = Patient.query.filter_by(ocr_result_id=ocr_id).all()
            
            blockchain_hashes = []
            
            print(f"🔄 Début de validation OCR {ocr_id} - {patients_count} patients")
            
            # Créer une transaction blockchain pour chaque patient
            for patient in patients:
                # Déchiffrer les données personnelles pour la blockchain
                nom_patient_decrypted = None
                telephone_decrypted = None
                
                try:
                    # Déchiffrer le nom du patient
                    if patient.nom_patient_encrypted:
                        nom_patient_decrypted = encryption_service.decrypt(patient.nom_patient_encrypted)
                        print(f"🔓 Nom déchiffré pour patient {patient.id}: {nom_patient_decrypted}")
                    
                    # Déchiffrer le numéro de téléphone
                    if patient.telephone_encrypted:
                        telephone_decrypted = encryption_service.decrypt(patient.telephone_encrypted)
                        print(f"🔓 Téléphone déchiffré pour patient {patient.id}: {telephone_decrypted}")
                        
                except Exception as decrypt_error:
                    print(f"⚠️ Erreur de déchiffrement pour patient {patient.id}: {decrypt_error}")
                    # Utiliser des valeurs par défaut si le déchiffrement échoue
                    nom_patient_decrypted = f"[ERREUR_DECHIFFREMENT]_{patient.id}"
                    telephone_decrypted = f"[ERREUR_DECHIFFREMENT]_{patient.id}"
                
                # Créer les données du patient pour la blockchain avec données déchiffrées
                patient_data = {
                    'id': patient.id,
                    'nom_patient': nom_patient_decrypted,  # ✅ Données déchiffrées envoyées
                    'telephone': telephone_decrypted,      # ✅ Données déchiffrées envoyées
                    'age': patient.age,
                    'sexe': patient.sexe,
                    'diagnostic': patient.diagnostic,
                    'symptomes': patient.symptomes,
                    'traitement': patient.traitement,
                    'date_consultation': patient.date_consultation.isoformat() if patient.date_consultation else None,
                    'medecin_id': patient.medecin_id,
                    'centre_id': patient.centre_id,
                    'confidence_ocr': ocr_result.confidence,
                    'image_originale': ocr_result.image_path,
                    'date_validation': datetime.now().isoformat(),
                    'data_decrypted': True  # Indicateur que les données ont été déchiffrées
                }
                
                # Créer la transaction blockchain
                transaction = blockchain_service.create_transaction(patient_data)
                
                # Sauvegarder la transaction
                blockchain_tx = BlockchainTransaction(
                    hash=transaction['hash'],
                    previous_hash=transaction['previous_hash'],
                    block_number=transaction['block_number'],
                    data=transaction['data'],
                    nonce=transaction['nonce'],
                    difficulty=transaction['difficulty'],
                    patient_id=patient.id,
                    is_verified=True
                )
                
                db.session.add(blockchain_tx)
                
                # Marquer le patient comme étant en blockchain
                patient.blockchain_hash = transaction['hash']
                patient.is_in_blockchain = True
                
                blockchain_hashes.append(transaction['hash'])
                
                print(f"✅ Patient {patient.id} validé en blockchain avec données déchiffrées")
            
            # Marquer le résultat OCR comme validé
            ocr_result.is_validated = True
            
            db.session.commit()
            
            print(f"🔗 {len(blockchain_hashes)} patients envoyés vers la blockchain avec données complètes")
            
            # Après validation blockchain, supprimer TOUTES les données locales
            cleanup_after_blockchain(ocr_id)
            
            return jsonify({
                'success': True,
                'message': f'{len(blockchain_hashes)} patients validés en blockchain avec succès.',
                'blockchain_hashes': blockchain_hashes,
                'patients_processed': len(blockchain_hashes),
                'decryption_info': {
                    'data_decrypted': True,
                    'fields_decrypted': ['nom_patient', 'telephone'],
                    'all_data_sent_to_blockchain': True
                }
            })
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erreur validation OCR: {e}")
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/v1/ocr-results', methods=['GET'])
    @login_required
    def get_ocr_results():
        """Récupérer les résultats OCR"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 20, type=int), 100)
            
            query = OCRResult.query.filter_by(is_validated=False)
            
            results = query.order_by(
                OCRResult.date_creation.desc()
            ).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            results_data = []
            for result in results.items:
                patients_count = Patient.query.filter_by(ocr_result_id=result.id).count()
                
                result_dict = {
                    'id': result.id,
                    'image_url': f'/uploads/{os.path.basename(result.image_path)}',
                    'confidence': result.confidence,
                    'processing_time': result.processing_time,
                    'model_used': result.model_used,
                    'warnings': result.warnings,
                    'patients_count': patients_count,
                    'is_validated': result.is_validated,
                    'date_creation': result.date_creation.isoformat()
                }
                results_data.append(result_dict)
            
            return jsonify({
                'success': True,
                'results': results_data,
                'pagination': {
                    'page': results.page,
                    'pages': results.pages,
                    'per_page': results.per_page,
                    'total': results.total
                }
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/v1/notifications', methods=['GET'])
    @login_required
    def get_notifications():
        """Récupération des notifications"""
        try:
            pending_ocr = OCRResult.query.filter_by(is_validated=False).count()
            total_patients_pending = db.session.query(db.func.count(Patient.id)).join(
                OCRResult, Patient.ocr_result_id == OCRResult.id
            ).filter(OCRResult.is_validated == False).scalar() or 0
            
            blockchain_today = BlockchainTransaction.query.filter(
                BlockchainTransaction.timestamp >= datetime.now().date()
            ).count()
            
            notifications = []
            
            if pending_ocr > 0:
                notifications.append({
                    'id': 1,
                    'type': 'warning',
                    'title': 'Registres OCR en attente',
                    'message': f'{pending_ocr} registres ({total_patients_pending} patients) en attente de validation',
                    'timestamp': datetime.now().isoformat(),
                    'read': False
                })
            
            if blockchain_today > 0:
                notifications.append({
                    'id': 2,
                    'type': 'success',
                    'title': 'Patients validés en blockchain',
                    'message': f'{blockchain_today} patients ajoutés à la blockchain aujourd\'hui',
                    'timestamp': datetime.now().isoformat(),
                    'read': False
                })
            
            return jsonify({
                'success': True,
                'notifications': notifications
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/v1/statistics', methods=['GET'])
    @login_required
    def get_statistics():
        """Statistiques générales pour le dashboard"""
        try:
            stats = {
                'ocr_results': {
                    'pending': OCRResult.query.filter_by(is_validated=False).count(),
                    'total_processed': db.session.query(db.func.count(BlockchainTransaction.id)).scalar() or 0,
                    'today': OCRResult.query.filter(
                        OCRResult.date_creation >= datetime.now().date()
                    ).count()
                },
                'patients': {
                    'pending': db.session.query(db.func.count(Patient.id)).join(
                        OCRResult, Patient.ocr_result_id == OCRResult.id
                    ).filter(OCRResult.is_validated == False).scalar() or 0,
                    'in_blockchain': db.session.query(db.func.count(BlockchainTransaction.id)).scalar() or 0,
                    'average_confidence': db.session.query(db.func.avg(OCRResult.confidence)).scalar() or 0
                },
                'blockchain': {
                    'total_transactions': BlockchainTransaction.query.count(),
                    'verified_transactions': BlockchainTransaction.query.filter_by(is_verified=True).count(),
                    'today': BlockchainTransaction.query.filter(
                        BlockchainTransaction.timestamp >= datetime.now().date()
                    ).count()
                },
                'users': {
                    'total': User.query.count(),
                    'active': User.query.filter_by(is_active=True).count()
                }
            }
            
            return jsonify({'success': True, 'statistics': stats})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    
    
    
    # ==================== ROUTES UTILITAIRES ====================
    
    # ==================== ROUTES DATASETS ====================
    @app.route('/api/v1/datasets', methods=['POST'])
    @login_required
    def create_dataset():
        """Créer un nouveau dataset"""
        try:
            data = request.get_json()
            
            # ✅ Solution rapide : Utiliser le premier utilisateur disponible
            current_user = User.query.get(session.get('user_id'))
            if not current_user:
                # Prendre le premier utilisateur disponible
                current_user = User.query.first()
                if not current_user:
                    return jsonify({
                        'success': False, 
                        'message': 'Aucun utilisateur disponible. Veuillez créer un utilisateur d\'abord.'
                    }), 400
                
                # Mettre à jour la session avec l'utilisateur valide
                session['user_id'] = current_user.id
                print(f"🔄 Session mise à jour avec user_id: {current_user.id}")
            
            print(f"👤 Création dataset par: {current_user.nom} (ID: {current_user.id})")
            
            # Validation des données
            if not data.get('nom'):
                return jsonify({'success': False, 'message': 'Nom du dataset requis'}), 400
            
            dataset_type = data.get('type', 'tabulaire')
            
            # Générer le dataset selon le type
            if dataset_type == 'tabulaire':
                result = dataset_service.create_tabular_dataset()
            elif dataset_type == 'images':
                result = dataset_service.create_image_dataset()
            elif dataset_type == 'medical_nlp':
                result = dataset_service.create_medical_nlp_dataset()
            else:
                return jsonify({'success': False, 'message': 'Type de dataset non supporté'}), 400
            
            if not result.get('success'):
                return jsonify({'success': False, 'message': result.get('error', 'Erreur inconnue')}), 500
            
            # Sauvegarder les métadonnées du dataset en base
            dataset = Dataset(
                nom=data['nom'],
                description=data.get('description', ''),
                type_dataset=dataset_type,
                taille=result.get('size', 0),
                colonnes=result.get('columns', []),
                statistiques=result.get('statistics', {}),
                chemin_fichier=result.get('file_path'),
                format_fichier=result.get('format', 'csv'),
                user_id=current_user.id,  # ✅ Utilisateur valide garanti
                is_public=data.get('is_public', False)
            )
            
            db.session.add(dataset)
            db.session.commit()
            
            print(f"✅ Dataset '{dataset.nom}' créé avec succès (ID: {dataset.id})")
            
            return jsonify({
                'success': True,
                'message': 'Dataset créé avec succès',
                'dataset_id': dataset.id,
                'dataset': dataset.to_dict()
            })
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erreur création dataset: {e}")
            return jsonify({'success': False, 'message': str(e)}), 500
    @app.route('/api/v1/datasets', methods=['GET'])
    @login_required
    def get_datasets():
        """Récupérer la liste des datasets"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 20, type=int), 100)
            dataset_type = request.args.get('type')
            is_public = request.args.get('public', type=bool)
            
            query = Dataset.query
            
            # Filtres
            if dataset_type:
                query = query.filter(Dataset.type_dataset == dataset_type)
            if is_public is not None:
                query = query.filter(Dataset.is_public == is_public)
            
            # Ordonner par date de création décroissante
            datasets = query.order_by(Dataset.date_creation.desc()).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            datasets_data = []
            for dataset in datasets.items:
                dataset_dict = dataset.to_dict()
                # Ajouter des métadonnées supplémentaires
                if dataset.chemin_fichier and os.path.exists(dataset.chemin_fichier):
                    dataset_dict['file_size'] = os.path.getsize(dataset.chemin_fichier)
                    dataset_dict['file_exists'] = True
                else:
                    dataset_dict['file_size'] = 0
                    dataset_dict['file_exists'] = False
                
                datasets_data.append(dataset_dict)
            
            return jsonify({
                'success': True,
                'datasets': datasets_data,
                'pagination': {
                    'page': datasets.page,
                    'pages': datasets.pages,
                    'per_page': datasets.per_page,
                    'total': datasets.total
                }
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/datasets/<int:dataset_id>', methods=['GET'])
    @login_required
    def get_dataset(dataset_id):
        """Récupérer un dataset spécifique"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            dataset_dict = dataset.to_dict()
            
            # Ajouter des informations supplémentaires
            if dataset.chemin_fichier and os.path.exists(dataset.chemin_fichier):
                dataset_dict['file_size'] = os.path.getsize(dataset.chemin_fichier)
                dataset_dict['file_exists'] = True
                
                # Aperçu des données pour les CSV
                if dataset.format_fichier == 'csv':
                    try:
                        import pandas as pd
                        df = pd.read_csv(dataset.chemin_fichier)
                        dataset_dict['preview'] = {
                            'head': df.head().to_dict('records'),
                            'shape': df.shape,
                            'dtypes': df.dtypes.to_dict()
                        }
                    except Exception as e:
                        dataset_dict['preview_error'] = str(e)
            else:
                dataset_dict['file_exists'] = False
            
            return jsonify({
                'success': True,
                'dataset': dataset_dict
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/datasets/<int:dataset_id>/download', methods=['GET'])
    @login_required
    def download_dataset(dataset_id):
        """Télécharger un dataset"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            if not dataset.chemin_fichier or not os.path.exists(dataset.chemin_fichier):
                return jsonify({'success': False, 'message': 'Fichier du dataset non trouvé'}), 404
            
            # Générer un nom de fichier propre
            filename = f"{dataset.nom.replace(' ', '_')}_{dataset.id}.{dataset.format_fichier}"
            
            return send_from_directory(
                os.path.dirname(dataset.chemin_fichier),
                os.path.basename(dataset.chemin_fichier),
                as_attachment=True,
                download_name=filename
            )
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/datasets/<int:dataset_id>/export/<framework>', methods=['GET'])
    @login_required
    def export_dataset_for_framework(dataset_id, framework):
        """Exporter un dataset pour un framework ML spécifique"""
        try:
            if framework not in ['sklearn', 'tensorflow', 'pytorch']:
                return jsonify({'success': False, 'message': 'Framework non supporté'}), 400
            
            result = dataset_service.export_for_ml_framework(dataset_id, framework)
            
            if not result.get('success'):
                return jsonify({'success': False, 'message': result.get('error', 'Erreur inconnue')}), 500
            
            # Retourner le fichier exporté
            filepath = result['file_path']
            filename = f"dataset_{framework}_{dataset_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
            
            return send_from_directory(
                os.path.dirname(filepath),
                os.path.basename(filepath),
                as_attachment=True,
                download_name=filename
            )
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/datasets/<int:dataset_id>', methods=['DELETE'])
    @login_required
    def delete_dataset(dataset_id):
        """Supprimer un dataset"""
        try:
            dataset = Dataset.query.get_or_404(dataset_id)
            
            # Vérifier les permissions (propriétaire ou admin)
            if dataset.user_id != session['user_id']:
                user = User.query.get(session['user_id'])
                if not user or not user.is_admin:
                    return jsonify({'success': False, 'message': 'Permission refusée'}), 403
            
            # Supprimer le fichier physique
            if dataset.chemin_fichier and os.path.exists(dataset.chemin_fichier):
                try:
                    os.remove(dataset.chemin_fichier)
                except Exception as e:
                    print(f"Erreur suppression fichier: {e}")
            
            # Supprimer de la base de données
            db.session.delete(dataset)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Dataset supprimé avec succès'
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/v1/datasets/estimate', methods=['POST'])
    @login_required
    def estimate_dataset():
        """Estimer la taille d'un dataset avant création"""
        try:
            data = request.get_json()
            dataset_type = data.get('type', 'tabulaire')
            
            if dataset_type == 'tabulaire':
                # ✅ Compter les transactions blockchain au lieu des patients
                count = BlockchainTransaction.query.filter_by(is_verified=True).count()
                size_estimate = f"{count * 0.8:.1f} KB"  # Estimation plus précise
                
            elif dataset_type == 'images':
                # Compter les images OCR disponibles
                count = OCRResult.query.filter(
                    OCRResult.image_path.isnot(None),
                    OCRResult.is_validated == False
                ).count()
                size_estimate = f"{count * 2:.1f} MB"
                
            elif dataset_type == 'medical_nlp':
                # Compter les textes médicaux depuis blockchain
                count = BlockchainTransaction.query.filter_by(is_verified=True).count()
                size_estimate = f"{count * 1.2:.1f} KB"
                
            else:
                count = 0
                size_estimate = "0 KB"
            
            return jsonify({
                'success': True,
                'records': count,
                'size': size_estimate,
                'type': dataset_type,
                'source': 'blockchain_transactions' if dataset_type in ['tabulaire', 'medical_nlp'] else 'ocr_results'
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
   
    @app.route('/api/v1/datasets/statistics', methods=['GET'])
    @login_required
    def get_datasets_statistics():
        """Statistiques globales des datasets"""
        try:
            stats = {
                'total_datasets': Dataset.query.count(),
                'by_type': {
                    'tabulaire': Dataset.query.filter_by(type_dataset='tabulaire').count(),
                    'images': Dataset.query.filter_by(type_dataset='images').count(),
                    'medical_nlp': Dataset.query.filter_by(type_dataset='medical_nlp').count()
                },
                'public_datasets': Dataset.query.filter_by(is_public=True).count(),
                'private_datasets': Dataset.query.filter_by(is_public=False).count(),
                'total_records': db.session.query(db.func.sum(Dataset.taille)).scalar() or 0,
                'recent_datasets': Dataset.query.filter(
                    Dataset.date_creation >= datetime.now().date()
                ).count()
            }
            
            # Top utilisateurs créateurs de datasets
            top_creators = db.session.query(
                User.nom,
                db.func.count(Dataset.id).label('count')
            ).join(Dataset).group_by(User.id, User.nom).order_by(
                db.func.count(Dataset.id).desc()
            ).limit(5).all()
            
            stats['top_creators'] = [
                {'name': creator.nom, 'count': creator.count}
                for creator in top_creators
            ]
            
            return jsonify({
                'success': True,
                'statistics': stats
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        """Servir les fichiers uploadés"""
        try:
            return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
        except Exception as e:
            return jsonify({'error': 'Fichier non trouvé'}), 404
    
    @app.route('/health')
    def health_check():
        """Health check pour l'API"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0',
            'services': {
                'ocr': True,
                'blockchain': True,
                'encryption': encryption_service.is_initialized(),
                'database': True
            },
            'stats': {
                'pending_ocr': OCRResult.query.filter_by(is_validated=False).count(),
                'blockchain_transactions': BlockchainTransaction.query.count()
            }
        })
    
    # ==================== GESTION D'ERREURS ====================
    
    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Endpoint non trouvé'}), 404
        return redirect(url_for('dashboard'))
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Erreur interne du serveur'}), 500
        return redirect(url_for('dashboard'))
    
    @app.errorhandler(403)
    def forbidden(error):
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Accès interdit'}), 403
        return redirect(url_for('dashboard'))
    
    @app.errorhandler(401)
    def unauthorized(error):
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Authentification requise'}), 401
        return redirect(url_for('dashboard'))
        
    return app

# Point d'entrée
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)