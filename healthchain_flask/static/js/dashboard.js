/**
 * HealthChain AI - Dashboard JavaScript
 * Advanced interactions and real-time updates - Version corrigée
 */

class HealthChainDashboard {
    constructor() {
        this.init();
        this.setupEventListeners();
        this.startRealTimeUpdates();
    }

    init() {
        this.sidebar = document.getElementById('sidebar');
        this.mainContent = document.getElementById('main-content');
        this.sidebarToggle = document.getElementById('sidebar-toggle');
        this.notificationsBtn = document.getElementById('notifications-btn');
        this.notificationsPanel = document.getElementById('notifications-panel');
        this.themeToggle = document.getElementById('theme-toggle');
        this.searchInput = document.querySelector('.search-input');
        
        this.isSidebarCollapsed = false;
        this.isDarkMode = localStorage.getItem('darkMode') === 'true';
        this.notifications = [];
        
        this.initializeTheme();
        this.initializeNotifications();
        this.initializeSearch();
    }

    // === Fonction utilitaire sécurisée pour Feather Icons ===
    safeFeatherReplace() {
        try {
            if (window.feather && typeof window.feather.replace === 'function') {
                window.feather.replace();
                return true;
            } else {
                console.warn('Feather Icons non disponible');
                return false;
            }
        } catch (error) {
            console.warn('Erreur Feather Icons:', error);
            return false;
        }
    }

    // === Icônes de fallback ===
    getIconFallback(iconName) {
        const iconMap = {
            'check-circle': '✅',
            'alert-triangle': '⚠️',
            'info': 'ℹ️',
            'x-circle': '❌',
            'bell': '🔔',
            'user': '👤',
            'settings': '⚙️',
            'home': '🏠',
            'sun': '☀️',
            'moon': '🌙',
            'menu': '☰',
            'search': '🔍'
        };
        return iconMap[iconName] || '•';
    }

    setupEventListeners() {
        // Sidebar toggle
        if (this.sidebarToggle) {
            this.sidebarToggle.addEventListener('click', () => this.toggleSidebar());
        }

        // Notifications
        if (this.notificationsBtn) {
            this.notificationsBtn.addEventListener('click', () => this.toggleNotifications());
        }

        // Close notifications when clicking outside
        document.addEventListener('click', (e) => {
            if (!this.notificationsPanel?.contains(e.target) && 
                !this.notificationsBtn?.contains(e.target)) {
                this.closeNotifications();
            }
        });

        // Theme toggle
        if (this.themeToggle) {
            this.themeToggle.addEventListener('click', () => this.toggleTheme());
        }

        // Search functionality
        if (this.searchInput) {
            this.searchInput.addEventListener('input', (e) => this.handleSearch(e.target.value));
            this.searchInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') {
                    this.performSearch(e.target.value);
                }
            });
        }

        // Close button for notifications panel
        const closeNotificationsBtn = document.getElementById('close-notifications');
        if (closeNotificationsBtn) {
            closeNotificationsBtn.addEventListener('click', () => this.closeNotifications());
        }

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboardShortcuts(e));

        // Page visibility change (for pausing real-time updates)
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.pauseRealTimeUpdates();
            } else {
                this.resumeRealTimeUpdates();
            }
        });
    }

    // === Sidebar Management ===
    toggleSidebar() {
        if (!this.sidebar || !this.mainContent) return;
        
        this.isSidebarCollapsed = !this.isSidebarCollapsed;
        
        if (this.isSidebarCollapsed) {
            this.sidebar.style.width = 'var(--sidebar-collapsed-width)';
            this.mainContent.style.marginLeft = 'var(--sidebar-collapsed-width)';
            this.sidebar.classList.add('collapsed');
        } else {
            this.sidebar.style.width = 'var(--sidebar-width)';
            this.mainContent.style.marginLeft = 'var(--sidebar-width)';
            this.sidebar.classList.remove('collapsed');
        }

        // Store preference
        localStorage.setItem('sidebarCollapsed', this.isSidebarCollapsed);
    }

    // === Theme Management ===
    initializeTheme() {
        if (this.isDarkMode) {
            document.body.classList.add('dark-mode');
            this.updateThemeIcon();
        }
    }

    toggleTheme() {
        this.isDarkMode = !this.isDarkMode;
        document.body.classList.toggle('dark-mode', this.isDarkMode);
        localStorage.setItem('darkMode', this.isDarkMode);
        this.updateThemeIcon();
        
        // Animate theme transition
        document.body.style.transition = 'background-color 0.3s ease, color 0.3s ease';
        setTimeout(() => {
            document.body.style.transition = '';
        }, 300);
    }

    updateThemeIcon() {
        const icon = this.themeToggle?.querySelector('[data-feather]');
        if (icon) {
            const iconName = this.isDarkMode ? 'moon' : 'sun';
            icon.setAttribute('data-feather', iconName);
            
            // Essayer Feather, sinon utiliser fallback
            if (!this.safeFeatherReplace()) {
                icon.innerHTML = this.getIconFallback(iconName);
                icon.removeAttribute('data-feather');
            }
        }
    }

    // === Notifications Management ===
    initializeNotifications() {
        this.loadNotifications();
        this.updateNotificationBadge();
    }

    async loadNotifications() {
        try {
            const response = await fetch('/api/v1/notifications');
            const data = await response.json();
            
            if (data.success) {
                this.notifications = data.notifications;
                this.renderNotifications();
                this.updateNotificationBadge();
            }
        } catch (error) {
            console.error('Erreur lors du chargement des notifications:', error);
        }
    }

    renderNotifications() {
        const container = document.querySelector('.panel-content');
        if (!container) return;

        container.innerHTML = this.notifications.map(notification => `
            <div class="notification-item" data-id="${notification.id}">
                <div class="notification-icon ${notification.type}">
                    <span class="icon-fallback">${this.getIconFallback(this.getNotificationIcon(notification.type))}</span>
                </div>
                <div class="notification-content">
                    <h4>${notification.title}</h4>
                    <p>${notification.message}</p>
                    <span class="time">${this.formatTime(notification.timestamp)}</span>
                </div>
            </div>
        `).join('');

        // Essayer d'utiliser Feather Icons si disponible
        this.safeFeatherReplace();
    }

    getNotificationIcon(type) {
        const icons = {
            success: 'check-circle',
            warning: 'alert-triangle',
            error: 'x-circle',
            info: 'info'
        };
        return icons[type] || 'bell';
    }

    addNotification(notification) {
        this.notifications.unshift({
            id: Date.now(),
            timestamp: new Date(),
            ...notification
        });

        // Limiter à 50 notifications
        if (this.notifications.length > 50) {
            this.notifications = this.notifications.slice(0, 50);
        }

        this.renderNotifications();
        this.updateNotificationBadge();
        this.showToast(notification);
    }

    updateNotificationBadge() {
        const badge = document.querySelector('.badge');
        const unreadCount = this.notifications.filter(n => !n.read).length;
        
        if (badge) {
            badge.textContent = unreadCount;
            badge.style.display = unreadCount > 0 ? 'block' : 'none';
        }
    }

    toggleNotifications() {
        if (this.notificationsPanel) {
            this.notificationsPanel.classList.toggle('active');
            
            if (this.notificationsPanel.classList.contains('active')) {
                // Marquer les notifications comme lues
                this.markNotificationsAsRead();
            }
        }
    }

    closeNotifications() {
        if (this.notificationsPanel) {
            this.notificationsPanel.classList.remove('active');
        }
    }

    markNotificationsAsRead() {
        this.notifications.forEach(notification => {
            notification.read = true;
        });
        this.updateNotificationBadge();
    }

    // === Search Functionality ===
    initializeSearch() {
        this.searchResults = [];
        this.searchDebounceTimer = null;
    }

    handleSearch(query) {
        // Debounce search
        clearTimeout(this.searchDebounceTimer);
        this.searchDebounceTimer = setTimeout(() => {
            if (query.length >= 2) {
                this.performSearch(query);
            } else {
                this.clearSearchResults();
            }
        }, 300);
    }

    async performSearch(query) {
        try {
            const response = await fetch(`/api/v1/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();
            
            if (data.success) {
                this.searchResults = data.results;
                this.showSearchResults();
            }
        } catch (error) {
            console.error('Erreur de recherche:', error);
        }
    }

    showSearchResults() {
        // Créer ou mettre à jour le dropdown de résultats
        let dropdown = document.querySelector('.search-dropdown');
        
        if (!dropdown) {
            dropdown = document.createElement('div');
            dropdown.className = 'search-dropdown';
            this.searchInput.parentNode.appendChild(dropdown);
        }

        dropdown.innerHTML = this.searchResults.map(result => `
            <div class="search-result-item" onclick="window.location.href='${result.url}'">
                <div class="result-icon">
                    <span>${this.getIconFallback(result.icon)}</span>
                </div>
                <div class="result-content">
                    <div class="result-title">${result.title}</div>
                    <div class="result-description">${result.description}</div>
                </div>
            </div>
        `).join('');

        dropdown.style.display = 'block';
    }

    clearSearchResults() {
        const dropdown = document.querySelector('.search-dropdown');
        if (dropdown) {
            dropdown.style.display = 'none';
        }
    }

    // === Real-time Updates ===
    startRealTimeUpdates() {
        this.updateInterval = setInterval(() => {
            this.updateDashboardStats();
            this.checkForNewNotifications();
        }, 30000); // Toutes les 30 secondes
    }

    pauseRealTimeUpdates() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
        }
    }

    resumeRealTimeUpdates() {
        this.startRealTimeUpdates();
    }

    async updateDashboardStats() {
        try {
            const response = await fetch('/api/v1/statistics');
            const data = await response.json();
            
            if (data.success) {
                this.updateStatCards(data.statistics);
            }
        } catch (error) {
            console.error('Erreur lors de la mise à jour des statistiques:', error);
        }
    }

    updateStatCards(stats) {
        // Mettre à jour les cartes de statistiques avec animation
        const statCards = document.querySelectorAll('.stat-card');
        
        statCards.forEach(card => {
            const number = card.querySelector('.stat-number');
            if (number) {
                const currentValue = parseInt(number.textContent) || 0;
                const newValue = this.getStatValue(card, stats);
                
                if (currentValue !== newValue) {
                    this.animateNumber(number, currentValue, newValue);
                }
            }
        });
    }

    getStatValue(card, stats) {
        // Logique pour déterminer quelle valeur afficher selon la carte
        if (card.classList.contains('primary')) {
            return stats.registres?.total || 0;
        } else if (card.classList.contains('secondary')) {
            return stats.blockchain?.total_blocks || 0;
        } else if (card.classList.contains('success')) {
            return stats.datasets?.total || 0;
        } else if (card.classList.contains('warning')) {
            return stats.users?.total || 0;
        }
        return 0;
    }

    animateNumber(element, from, to) {
        const duration = 1000;
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const currentValue = Math.round(from + (to - from) * this.easeOutCubic(progress));
            element.textContent = currentValue;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    easeOutCubic(t) {
        return 1 - Math.pow(1 - t, 3);
    }

    async checkForNewNotifications() {
        try {
            const response = await fetch('/api/v1/notifications/new');
            const data = await response.json();
            
            if (data.success && data.notifications.length > 0) {
                data.notifications.forEach(notification => {
                    this.addNotification(notification);
                });
            }
        } catch (error) {
            console.error('Erreur lors de la vérification des nouvelles notifications:', error);
        }
    }

    // === Toast Notifications ===
    showToast(notification) {
        const toast = document.createElement('div');
        toast.className = `notification ${notification.type} show`;
        toast.innerHTML = `
            <span class="toast-icon">${this.getIconFallback(this.getNotificationIcon(notification.type))}</span>
            <span>${notification.message}</span>
        `;
        
        document.body.appendChild(toast);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 5000);
        
        // Close on click
        toast.addEventListener('click', () => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        });
    }

    // === Keyboard Shortcuts ===
    handleKeyboardShortcuts(e) {
        // Ctrl/Cmd + K pour la recherche
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            this.searchInput?.focus();
        }
        
        // Escape pour fermer les panneaux
        if (e.key === 'Escape') {
            this.closeNotifications();
            this.clearSearchResults();
        }
        
        // Ctrl/Cmd + B pour toggle sidebar
        if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
            e.preventDefault();
            this.toggleSidebar();
        }
    }

    // === Utility Functions ===
    formatTime(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diffInMinutes = Math.floor((now - time) / (1000 * 60));
        
        if (diffInMinutes < 1) return 'À l\'instant';
        if (diffInMinutes < 60) return `Il y a ${diffInMinutes} min`;
        
        const diffInHours = Math.floor(diffInMinutes / 60);
        if (diffInHours < 24) return `Il y a ${diffInHours}h`;
        
        const diffInDays = Math.floor(diffInHours / 24);
        return `Il y a ${diffInDays}j`;
    }

    // === API Helpers ===
    async apiCall(endpoint, options = {}) {
        try {
            const response = await fetch(endpoint, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });
            
            return await response.json();
        } catch (error) {
            console.error('Erreur API:', error);
            this.showToast({
                type: 'error',
                message: 'Erreur de connexion au serveur'
           });
           throw error;
       }
   }

   // === Cleanup ===
   destroy() {
       // Nettoyer les intervals
       if (this.updateInterval) {
           clearInterval(this.updateInterval);
       }

       if (this.searchDebounceTimer) {
           clearTimeout(this.searchDebounceTimer);
       }
   }
}

// === Global Functions ===

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Supprimer immédiatement le loading overlay
    const loadingOverlay = document.getElementById('loading-overlay');
    if (loadingOverlay) {
        loadingOverlay.style.display = 'none';
    }
    
    // Initialiser le dashboard
    window.healthChainDashboard = new HealthChainDashboard();
    console.log('Dashboard initialisé');
});

// Global notification function
function showNotification(message, type = 'info') {
   if (window.healthChainDashboard) {
       window.healthChainDashboard.showToast({ message, type });
   }
}

// Global API helper
async function apiCall(endpoint, options = {}) {
   if (window.healthChainDashboard) {
       return await window.healthChainDashboard.apiCall(endpoint, options);
   }
   throw new Error('Dashboard not initialized');
}

// Export for use in other scripts
window.HealthChainAPI = {
   showNotification,
   apiCall
};