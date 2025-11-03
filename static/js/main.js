// JavaScript principal pour Altify Web
document.addEventListener('DOMContentLoaded', function() {
    // Gestion du thème
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;
    
    // Charger le thème sauvegardé
    const savedTheme = localStorage.getItem('altify-theme');
    if (savedTheme === 'dark') {
        body.classList.add('dark-theme');
        updateThemeIcon(true);
    }
    
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            const isDark = body.classList.toggle('dark-theme');
            localStorage.setItem('altify-theme', isDark ? 'dark' : 'light');
            updateThemeIcon(isDark);
            
            // Envoyer au serveur si l'utilisateur est connecté
            if (window.userAuthenticated) {
                fetch('/api/update-theme/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCsrfToken()
                    },
                    body: JSON.stringify({ darkMode: isDark })
                });
            }
        });
    }
    
    function updateThemeIcon(isDark) {
        const icon = themeToggle.querySelector('i');
        if (isDark) {
            icon.className = 'fas fa-sun';
            themeToggle.title = 'Mode clair';
        } else {
            icon.className = 'fas fa-moon';
            themeToggle.title = 'Mode sombre';
        }
    }
    
    // Utilitaires
    function getCsrfToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
    }
    
    function showToast(title, message, type = 'info') {
        const toastContainer = document.getElementById('toast-container');
        if (!toastContainer) return;
        
        const toastId = 'toast-' + Date.now();
        const iconClass = {
            'success': 'fas fa-check-circle',
            'error': 'fas fa-exclamation-triangle',
            'warning': 'fas fa-exclamation-circle',
            'info': 'fas fa-info-circle'
        }[type] || 'fas fa-info-circle';
        
        const toastHtml = `
            <div class="toast" id="${toastId}" role="alert">
                <div class="toast-header">
                    <i class="${iconClass} me-2"></i>
                    <strong class="me-auto">${title}</strong>
                    <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
                </div>
                <div class="toast-body">
                    ${message}
                </div>
            </div>
        `;
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement);
        toast.show();
        
        // Supprimer le toast après fermeture
        toastElement.addEventListener('hidden.bs.toast', function() {
            toastElement.remove();
        });
    }
    
    // Exposer les utilitaires globalement
    window.altifyUtils = {
        showToast,
        getCsrfToken
    };
    
    // Animation au scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animationPlayState = 'running';
            }
        });
    }, observerOptions);
    
    // Observer tous les éléments avec animation
    document.querySelectorAll('.card, .result-item').forEach(el => {
        observer.observe(el);
    });
    
    // Gestion des alertes dismissibles
    document.addEventListener('click', function(e) {
        if (e.target.matches('.alert .btn-close')) {
            const alert = e.target.closest('.alert');
            alert.style.animation = 'slideInLeft 0.3s ease reverse';
            setTimeout(() => alert.remove(), 300);
        }
    });
    
    // Amélioration de l'accessibilité
    document.addEventListener('keydown', function(e) {
        // ESC pour fermer les modales et overlays
        if (e.key === 'Escape') {
            const loadingOverlay = document.querySelector('.loading-overlay:not(.d-none)');
            if (loadingOverlay) {
                // Ne pas fermer si c'est un chargement en cours
                return;
            }
        }
        
        // Navigation au clavier pour les résultats
        if (e.key === 'Tab') {
            const focusedElement = document.activeElement;
            if (focusedElement.classList.contains('result-item')) {
                focusedElement.style.transform = 'translateY(-3px)';
                focusedElement.addEventListener('blur', function() {
                    this.style.transform = '';
                }, { once: true });
            }
        }
    });
    
    // Préchargement des images pour de meilleures performances
    function preloadImage(src) {
        return new Promise((resolve, reject) => {
            const img = new Image();
            img.onload = () => resolve(img);
            img.onerror = reject;
            img.src = src;
        });
    }
    
    // Gestion des erreurs réseau
    window.addEventListener('online', function() {
        showToast('Connexion', 'Connexion Internet rétablie', 'success');
    });
    
    window.addEventListener('offline', function() {
        showToast('Connexion', 'Connexion Internet perdue', 'warning');
    });
    
    // Performance monitoring
    if ('performance' in window) {
        window.addEventListener('load', function() {
            setTimeout(function() {
                const loadTime = performance.timing.loadEventEnd - performance.timing.navigationStart;
                console.log('Page load time:', loadTime + 'ms');
                
                // Envoyer les métriques si nécessaire
                if (loadTime > 3000) {
                    console.warn('Page load time is slow:', loadTime + 'ms');
                }
            }, 0);
        });
    }
});