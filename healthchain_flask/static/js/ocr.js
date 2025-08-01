/**
 * HealthChain AI - OCR Interface JavaScript
 * Version simplifiée pour la gestion des résultats OCR
 */

class OCRManager {
    constructor() {
        this.filters = {
            confidence: '',
            status: '',
            period: 'all'
        };
        this.selectedResults = new Set();
        this.currentEditId = null;
        
        this.init();
    }

    init() {
        this.setupFilters();
        this.setupBulkActions();
        this.setupModals();
        this.setupSearch();
    }

    // === Filtres ===
    setupFilters() {
        const filterElements = {
            confidence: document.getElementById('confidence-filter'),
            status: document.getElementById('status-filter'),
            period: document.getElementById('period-filter')
        };

        Object.entries(filterElements).forEach(([key, element]) => {
            if (element) {
                element.addEventListener('change', (e) => {
                    this.filters[key] = e.target.value;
                    this.applyFilters();
                });
            }
        });
    }

    applyFilters() {
        const cards = document.querySelectorAll('.ocr-result-card');
        let visibleCount = 0;

        cards.forEach(card => {
            let isVisible = true;

            // Filtre confiance
            if (this.filters.confidence) {
                const confidence = parseInt(card.dataset.confidence);
                switch (this.filters.confidence) {
                    case 'high':
                        if (confidence < 80) isVisible = false;
                        break;
                    case 'medium':
                        if (confidence < 60 || confidence >= 80) isVisible = false;
                        break;
                    case 'low':
                        if (confidence >= 60) isVisible = false;
                        break;
                }
            }

            // Filtre statut
            if (this.filters.status && card.dataset.status !== this.filters.status) {
                isVisible = false;
            }

            card.style.display = isVisible ? 'block' : 'none';
            if (isVisible) visibleCount++;
        });

        this.updateFilterStats(visibleCount, cards.length);
    }

    updateFilterStats(visible, total) {
        const statsElement = document.querySelector('.filter-stats');
        if (statsElement) {
            statsElement.textContent = `${visible} sur ${total} résultats`;
        }
    }

    // === Recherche ===
    setupSearch() {
        const searchInput = document.getElementById('hash-search');
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    this.searchResults(e.target.value);
                }, 300);
            });
        }
    }

    searchResults(query) {
        const cards = document.querySelectorAll('.ocr-result-card');
        const searchTerm = query.toLowerCase();

        cards.forEach(card => {
            const hash = card.querySelector('.hash-short')?.textContent.toLowerCase() || '';
            const blockNumber = card.querySelector('.block-number')?.textContent.toLowerCase() || '';
            const patientName = card.querySelector('.patient-name')?.textContent.toLowerCase() || '';

            const matches = hash.includes(searchTerm) || 
                           blockNumber.includes(searchTerm) || 
                           patientName.includes(searchTerm);

            card.style.display = matches ? 'block' : 'none';
        });
    }

    // === Actions en lot ===
    setupBulkActions() {
        const selectAllCheckbox = document.getElementById('select-all-results');
        if (selectAllCheckbox) {
            selectAllCheckbox.addEventListener('change', (e) => {
                this.toggleSelectAll(e.target.checked);
            });
        }

        // Checkboxes individuelles
        document.addEventListener('change', (e) => {
            if (e.target.classList.contains('result-checkbox')) {
                this.handleResultSelection(e.target);
            }
        });
    }

    toggleSelectAll(checked) {
        const visibleCards = document.querySelectorAll('.ocr-result-card:not([style*="display: none"])');
        
        visibleCards.forEach(card => {
            const checkbox = card.querySelector('.result-checkbox');
            const resultId = card.dataset.resultId;
            
            if (checkbox) {
                checkbox.checked = checked;
                
                if (checked) {
                    this.selectedResults.add(resultId);
                    card.classList.add('selected');
                } else {
                    this.selectedResults.delete(resultId);
                    card.classList.remove('selected');
                }
            }
        });

        this.updateBulkActionsBar();
    }

    handleResultSelection(checkbox) {
        const card = checkbox.closest('.ocr-result-card');
        const resultId = card.dataset.resultId;
        
        if (checkbox.checked) {
            this.selectedResults.add(resultId);
            card.classList.add('selected');
        } else {
            this.selectedResults.delete(resultId);
            card.classList.remove('selected');
        }

        this.updateBulkActionsBar();
    }

    updateBulkActionsBar() {
        const bulkActionsBar = document.querySelector('.bulk-actions-bar');
        const selectedCount = this.selectedResults.size;
        
        if (bulkActionsBar) {
            const countElement = bulkActionsBar.querySelector('.selected-count');
            if (countElement) {
                countElement.textContent = selectedCount;
            }
            
            bulkActionsBar.style.display = selectedCount > 0 ? 'flex' : 'none';
        }
    }

    // === Modales ===
    setupModals() {
        // Modal image
        const imageModal = document.getElementById('image-modal');
        if (imageModal) {
            imageModal.querySelector('.modal-backdrop')?.addEventListener('click', () => {
                this.closeImageModal();
            });
            imageModal.querySelector('.close-btn')?.addEventListener('click', () => {
                this.closeImageModal();
            });
        }

        // Modal édition
        const editModal = document.getElementById('edit-modal');
        if (editModal) {
            editModal.querySelector('.modal-backdrop')?.addEventListener('click', () => {
                this.closeEditModal();
            });
            editModal.querySelector('.close-btn')?.addEventListener('click', () => {
                this.closeEditModal();
            });
        }
    }

    // === Actions sur les résultats ===
    validateResult(id) {
        fetch(`/api/v1/ocr-results/${id}/validate`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                this.showNotification('Résultat validé', 'success');
                location.reload();
            } else {
                this.showNotification('Erreur lors de la validation', 'error');
            }
        })
        .catch(error => {
            console.error('Erreur:', error);
            this.showNotification('Erreur de connexion', 'error');
        });
    }

    deleteResult(id) {
        if (confirm('Êtes-vous sûr de vouloir supprimer ce résultat ?')) {
            fetch(`/api/v1/ocr-results/${id}`, {
                method: 'DELETE'
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    this.showNotification('Résultat supprimé', 'success');
                    location.reload();
                } else {
                    this.showNotification('Erreur lors de la suppression', 'error');
                }
            })
            .catch(error => {
                console.error('Erreur:', error);
                this.showNotification('Erreur de connexion', 'error');
            });
        }
    }

    editResult(id) {
        this.currentEditId = id;
        
        fetch(`/api/v1/ocr-results/${id}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    this.populateEditForm(data.result);
                    this.openEditModal();
                }
            })
            .catch(error => {
                console.error('Erreur:', error);
                this.showNotification('Erreur lors du chargement', 'error');
            });
    }

    populateEditForm(result) {
        const formFields = {
            'edit-nom': result.extracted_data.nom_patient || '',
            'edit-diagnostic': result.extracted_data.diagnostic || '',
            'edit-age': result.extracted_data.age || '',
            'edit-sexe': result.extracted_data.sexe || '',
            'edit-symptomes': Array.isArray(result.extracted_data.symptomes) 
                ? result.extracted_data.symptomes.join(', ') 
                : result.extracted_data.symptomes || '',
            'edit-traitement': result.extracted_data.traitement || ''
        };

        Object.entries(formFields).forEach(([fieldId, value]) => {
            const field = document.getElementById(fieldId);
            if (field) {
                field.value = value;
            }
        });
    }

    saveEdit() {
        if (!this.currentEditId) return;
        
        const formData = {
            nom_patient: document.getElementById('edit-nom').value,
            diagnostic: document.getElementById('edit-diagnostic').value,
            age: document.getElementById('edit-age').value,
            sexe: document.getElementById('edit-sexe').value,
            symptomes: document.getElementById('edit-symptomes').value.split(',').map(s => s.trim()),
            traitement: document.getElementById('edit-traitement').value
        };
        
        fetch(`/api/v1/ocr-results/${this.currentEditId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                this.showNotification('Résultat modifié avec succès', 'success');
                this.closeEditModal();
                location.reload();
            } else {
                this.showNotification('Erreur lors de la modification', 'error');
            }
        })
        .catch(error => {
            console.error('Erreur:', error);
            this.showNotification('Erreur de connexion', 'error');
        });
    }

    // === Validation en lot ===
    bulkValidate() {
        const pendingCards = document.querySelectorAll('.ocr-result-card[data-status="pending"]');
        if (pendingCards.length === 0) {
            this.showNotification('Aucun résultat en attente', 'info');
            return;
        }
        
        if (confirm(`Valider ${pendingCards.length} résultats en attente ?`)) {
            const ids = Array.from(pendingCards).map(card => 
                card.querySelector('.result-id').textContent.replace('#', '')
            );
            
            fetch('/api/v1/ocr-results/bulk-validate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ ids })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    this.showNotification(`${data.validated_count} résultats validés`, 'success');
                    location.reload();
                } else {
                    this.showNotification('Erreur lors de la validation', 'error');
                }
            })
            .catch(error => {
                console.error('Erreur:', error);
                this.showNotification('Erreur de connexion', 'error');
            });
        }
    }

    exportResults() {
        window.open('/api/v1/ocr-results/export', '_blank');
    }

    // === Gestion des modales ===
    openImageModal(src) {
        const modal = document.getElementById('image-modal');
        const modalImage = document.getElementById('modal-image');
        
        if (modal && modalImage) {
            modalImage.src = src;
            modal.classList.add('active');
            document.body.style.overflow = 'hidden';
        }
    }

    closeImageModal() {
        const modal = document.getElementById('image-modal');
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = 'auto';
        }
    }

    openEditModal() {
        const modal = document.getElementById('edit-modal');
        if (modal) {
            modal.classList.add('active');
            document.body.style.overflow = 'hidden';
        }
    }

    closeEditModal() {
        const modal = document.getElementById('edit-modal');
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = 'auto';
            this.currentEditId = null;
        }
    }

    // === Notifications ===
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `
            <i data-feather="${type === 'success' ? 'check-circle' : type === 'error' ? 'x-circle' : 'info'}"></i>
            <span>${message}</span>
        `;
        
        document.body.appendChild(notification);
        
        if (window.feather) {
            feather.replace();
        }
        
        // Animation d'entrée
        setTimeout(() => notification.classList.add('show'), 100);
        
        // Suppression automatique
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }
}

// === Fonctions globales ===
function validateResult(id) {
    window.ocrManager.validateResult(id);
}

function deleteResult(id) {
    window.ocrManager.deleteResult(id);
}

function editResult(id) {
    window.ocrManager.editResult(id);
}

function openImageModal(src) {
    window.ocrManager.openImageModal(src);
}

function closeImageModal() {
    window.ocrManager.closeImageModal();
}

function closeEditModal() {
    window.ocrManager.closeEditModal();
}

function saveEdit() {
    window.ocrManager.saveEdit();
}

function bulkValidate() {
    window.ocrManager.bulkValidate();
}

function exportResults() {
    window.ocrManager.exportResults();
}

// === Initialisation ===
document.addEventListener('DOMContentLoaded', () => {
    window.ocrManager = new OCRManager();
});