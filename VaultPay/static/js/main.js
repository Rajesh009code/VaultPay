// Vault Pay - Main JavaScript

// ========== 3D BACKGROUND SETUP ==========
let scene, camera, renderer, particles = [];

function init3DBackground() {
    const container = document.getElementById('canvas-container');
    if (!container) return;
    
    try {
        scene = new THREE.Scene();
        camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        renderer = new THREE.WebGLRenderer({ alpha: true });
        
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setClearColor(0x000000, 0);
        container.appendChild(renderer.domElement);
        
        // Create floating particles
        const geometry = new THREE.BufferGeometry();
        const particleCount = 1000;
        const positions = new Float32Array(particleCount * 3);
        
        for (let i = 0; i < particleCount; i++) {
            positions[i * 3] = (Math.random() - 0.5) * 100;
            positions[i * 3 + 1] = (Math.random() - 0.5) * 60;
            positions[i * 3 + 2] = (Math.random() - 0.5) * 50 - 20;
        }
        
        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        
        const material = new THREE.PointsMaterial({
            color: 0x00f0ff,
            size: 0.08,
            transparent: true,
            opacity: 0.4
        });
        
        particles = new THREE.Points(geometry, material);
        scene.add(particles);
        
        camera.position.z = 30;
        animate3D();
    } catch(e) {
        console.log("3D background error:", e);
    }
}

function animate3D() {
    requestAnimationFrame(animate3D);
    if (particles) {
        particles.rotation.x += 0.0005;
        particles.rotation.y += 0.001;
    }
    if (renderer && scene && camera) {
        renderer.render(scene, camera);
    }
}

window.addEventListener('resize', () => {
    if (camera && renderer) {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    }
});

// ========== PRELOADER ==========
function initPreloader() {
    setTimeout(function() {
        var preloader = document.querySelector('.preloader');
        if (preloader) preloader.classList.add('fade-out');
    }, 2000);
}

// ========== NAVBAR SCROLL EFFECT ==========
function initNavbar() {
    var navbar = document.querySelector('.navbar');
    if (!navbar) return;
    
    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            navbar.style.padding = '0.7rem 0';
            navbar.style.background = 'rgba(5, 6, 8, 0.98)';
        } else {
            navbar.style.padding = '1rem 0';
            navbar.style.background = 'rgba(5, 6, 8, 0.95)';
        }
    });
}

// ========== FLASH MESSAGES ==========
function initFlashMessages() {
    var alerts = document.querySelectorAll('.alert');
    for (var i = 0; i < alerts.length; i++) {
        (function(alert) {
            setTimeout(function() {
                alert.style.opacity = '0';
                alert.style.transform = 'translateX(100px)';
                setTimeout(function() {
                    if (alert && alert.parentNode) alert.remove();
                }, 300);
            }, 4000);
        })(alerts[i]);
    }
}

// ========== TOAST NOTIFICATION ==========
function showToast(message, type) {
    type = type || 'success';
    var container = document.querySelector('.flash-messages');
    if (!container) {
        container = document.createElement('div');
        container.className = 'flash-messages';
        document.body.appendChild(container);
    }
    
    var toast = document.createElement('div');
    toast.className = 'alert alert-' + type;
    toast.innerHTML = '<i class="fas fa-' + (type === 'success' ? 'check-circle' : 'exclamation-circle') + '"></i> ' + message;
    container.appendChild(toast);
    
    setTimeout(function() {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100px)';
        setTimeout(function() {
            if (toast && toast.parentNode) toast.remove();
        }, 300);
    }, 4000);
}

// ========== COPY TO CLIPBOARD ==========
window.copyToClipboard = function(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('Copied to clipboard!', 'success');
    }).catch(function() {
        showToast('Failed to copy!', 'danger');
    });
};

// ========== MOBILE MENU ==========
function initMobileMenu() {
    var mobileBtn = document.getElementById('mobileMenuBtn');
    var closeBtn = document.getElementById('closeMenuBtn');
    var mobileMenu = document.getElementById('mobileMenu');
    
    if (mobileBtn) {
        mobileBtn.addEventListener('click', function() {
            if (mobileMenu) mobileMenu.classList.add('active');
        });
    }
    
    if (closeBtn) {
        closeBtn.addEventListener('click', function() {
            if (mobileMenu) mobileMenu.classList.remove('active');
        });
    }
    
    document.addEventListener('click', function(e) {
        if (mobileMenu && mobileMenu.classList.contains('active')) {
            if (!mobileMenu.contains(e.target) && mobileBtn && !mobileBtn.contains(e.target)) {
                mobileMenu.classList.remove('active');
            }
        }
    });
}

// ========== FAQ ACCORDION ==========
function initFaqAccordion() {
    var faqItems = document.querySelectorAll('.faq-item');
    for (var i = 0; i < faqItems.length; i++) {
        var question = faqItems[i].querySelector('.faq-question');
        if (question) {
            (function(item) {
                question.addEventListener('click', function() {
                    item.classList.toggle('active');
                });
            })(faqItems[i]);
        }
    }
}

// ========== CONTACT FORM ==========
function initContactForm() {
    var contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            showToast('Thank you for your message! Our team will get back to you within 24 hours.', 'success');
            this.reset();
        });
    }
}

// ========== TRANSACTION FILTERS ==========
function initTransactionFilters() {
    var filterBtns = document.querySelectorAll('.filter-btn, .filter-tab');
    for (var i = 0; i < filterBtns.length; i++) {
        (function(btn) {
            btn.addEventListener('click', function() {
                for (var j = 0; j < filterBtns.length; j++) {
                    filterBtns[j].classList.remove('active');
                }
                this.classList.add('active');
                
                var filter = this.textContent.toLowerCase();
                var transactions = document.querySelectorAll('.tx-item, .tx-item-enhanced');
                for (var k = 0; k < transactions.length; k++) {
                    var tx = transactions[k];
                    var amountEl = tx.querySelector('.tx-amount, .tx-amount-enhanced');
                    var isPositive = false;
                    if (amountEl) {
                        isPositive = amountEl.classList.contains('positive') || amountEl.classList.contains('amount-received');
                    }
                    if (filter === 'sent') {
                        tx.style.display = isPositive ? 'none' : 'flex';
                    } else if (filter === 'received') {
                        tx.style.display = isPositive ? 'flex' : 'none';
                    } else {
                        tx.style.display = 'flex';
                    }
                }
            });
        })(filterBtns[i]);
    }
}

// ========== TRANSACTION FORM ==========
function initTransactionForm() {
    var transferForm = document.getElementById('transferForm');
    if (!transferForm) return;
    
    transferForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        var formData = new FormData(transferForm);
        var submitBtn = transferForm.querySelector('button[type="submit"]');
        var originalText = submitBtn.innerHTML;
        
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
        
        fetch(transferForm.action, {
            method: 'POST',
            body: formData,
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(function(response) { return response.json(); })
        .then(function(data) {
            if (data.success) {
                showTransactionSuccess(data.amount, data.recipient, data.tx_hash);
                setTimeout(function() { location.reload(); }, 3000);
            } else {
                showToast(data.error || 'Transaction failed!', 'danger');
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalText;
            }
        })
        .catch(function() {
            showToast('Transaction failed! Please try again.', 'danger');
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalText;
        });
    });
}

// ========== TRANSACTION SUCCESS MODAL ==========
function showTransactionSuccess(amount, recipient, txHash) {
    var modal = document.getElementById('transactionModal');
    if (modal) {
        var amountSpan = document.getElementById('txAmount');
        var recipientSpan = document.getElementById('txRecipient');
        var hashSpan = document.getElementById('txHash');
        var timeSpan = document.getElementById('txTime');
        
        if (amountSpan) amountSpan.textContent = '₹' + parseFloat(amount).toLocaleString();
        if (recipientSpan) recipientSpan.textContent = recipient || 'Self Transfer';
        if (hashSpan) hashSpan.textContent = txHash || '0x' + Math.random().toString(36).substring(2, 18);
        if (timeSpan) timeSpan.textContent = new Date().toLocaleString();
        
        modal.style.display = 'flex';
        createConfetti();
        
        setTimeout(function() {
            closeTransactionModal();
        }, 4000);
    }
}

window.closeTransactionModal = function() {
    var modal = document.getElementById('transactionModal');
    if (modal) modal.style.display = 'none';
};

// ========== CONFETTI EFFECT ==========
function createConfetti() {
    var colors = ['#00f0ff', '#b84dff', '#ff4dd0', '#00ff88'];
    for (var i = 0; i < 100; i++) {
        var confetti = document.createElement('div');
        var size = Math.random() * 10 + 5;
        var color = colors[Math.floor(Math.random() * colors.length)];
        confetti.style.cssText = 'position: fixed; top: -10px; left: ' + Math.random() * 100 + '%; width: ' + size + 'px; height: ' + size + 'px; background: ' + color + '; border-radius: ' + (Math.random() > 0.5 ? '50%' : '2px') + '; pointer-events: none; z-index: 10000; animation: confettiFall ' + (Math.random() * 3 + 2) + 's linear forwards;';
        document.body.appendChild(confetti);
        setTimeout(function(c) { return function() { if(c && c.parentNode) c.remove(); }; }(confetti), 5000);
    }
}

// Add confetti style if not exists
if (!document.querySelector('#confetti-style')) {
    var style = document.createElement('style');
    style.id = 'confetti-style';
    style.textContent = '@keyframes confettiFall { 0% { transform: translateY(0) rotate(0deg); opacity: 1; } 100% { transform: translateY(100vh) rotate(720deg); opacity: 0; } }';
    document.head.appendChild(style);
}

// ========== SMOOTH SCROLL ==========
function initSmoothScroll() {
    var links = document.querySelectorAll('a[href^="#"]');
    for (var i = 0; i < links.length; i++) {
        (function(link) {
            link.addEventListener('click', function(e) {
                var href = link.getAttribute('href');
                if (href === '#') return;
                var target = document.querySelector(href);
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth' });
                }
            });
        })(links[i]);
    }
}

// ========== STAT COUNTERS ==========
function initStatCounters() {
    var stats = document.querySelectorAll('.stat-value');
    for (var i = 0; i < stats.length; i++) {
        (function(stat) {
            var originalText = stat.innerText;
            var target = parseInt(originalText.replace(/[^0-9]/g, ''));
            if (!isNaN(target) && target > 0) {
                var current = 0;
                var increment = target / 50;
                var updateCounter = function() {
                    current += increment;
                    if (current < target) {
                        stat.innerText = Math.floor(current) + (originalText.includes('+') ? '+' : '') + (originalText.includes('Cr') ? 'Cr+' : '');
                        requestAnimationFrame(updateCounter);
                    } else {
                        stat.innerText = originalText;
                    }
                };
                updateCounter();
            }
        })(stats[i]);
    }
}

// ========== INITIALIZE EVERYTHING ==========
document.addEventListener('DOMContentLoaded', function() {
    init3DBackground();
    initPreloader();
    initNavbar();
    initFlashMessages();
    initMobileMenu();
    initSmoothScroll();
    initFaqAccordion();
    initContactForm();
    initTransactionFilters();
    initTransactionForm();
    initStatCounters();
});