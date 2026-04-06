// =========================================
// BlockCert - Main JavaScript
// =========================================

// Auto-dismiss alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss flash messages
    const alerts = document.querySelectorAll('.alert.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });

    // Copy to clipboard with feedback
    window.copyText = function(fieldId) {
        const field = document.getElementById(fieldId);
        if (field) {
            navigator.clipboard.writeText(field.value).then(() => {
                showToast('Copied to clipboard!', 'success');
            }).catch(() => {
                field.select();
                document.execCommand('copy');
                showToast('Copied!', 'success');
            });
        }
    };

    // Certificate ID formatter - uppercase input
    const certInput = document.querySelector('input[name="certificate_id"]');
    if (certInput) {
        certInput.addEventListener('input', function() {
            const cursorPos = this.selectionStart;
            this.value = this.value.toUpperCase();
            this.setSelectionRange(cursorPos, cursorPos);
        });
    }

    // Animate stats counter
    const statNumbers = document.querySelectorAll('.fw-bold.text-primary, .fw-bold.text-success, .fw-bold.text-warning, .fw-bold.text-info');
    statNumbers.forEach(el => {
        const target = parseInt(el.textContent);
        if (!isNaN(target) && target > 0) {
            animateCounter(el, target);
        }
    });

    // Blockchain hash display - add monospace
    document.querySelectorAll('code').forEach(el => {
        el.style.fontFamily = "'Courier New', monospace";
        el.style.fontSize = '0.8rem';
    });
});

// Animate counter from 0 to target
function animateCounter(element, target) {
    let current = 0;
    const duration = 1000;
    const step = Math.ceil(target / (duration / 30));
    const timer = setInterval(() => {
        current += step;
        if (current >= target) {
            element.textContent = target;
            clearInterval(timer);
        } else {
            element.textContent = current;
        }
    }, 30);
}

// Toast notification
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0 show`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body fw-bold">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    toastContainer.appendChild(toast);
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

// QR Code scanner placeholder (requires jsQR or similar library)
function initQRScanner() {
    console.log('QR Scanner: Use a mobile device to scan QR codes');
}

// Print certificate
function printCertificate() {
    window.print();
}

// Verify certificate via API
async function verifyCertificateAPI(certId) {
    try {
        const response = await fetch(`/api/validate/${certId}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Verification error:', error);
        return null;
    }
}

// Blockchain status checker
async function checkBlockchainStatus() {
    try {
        const response = await fetch('/api/blockchain');
        const data = await response.json();
        return data;
    } catch (error) {
        return null;
    }
}
