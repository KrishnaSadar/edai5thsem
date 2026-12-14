// Interactive functionality for the architecture diagram

document.addEventListener('DOMContentLoaded', function () {
    // Initialize all expandable sections
    initializeLayerCards();
    initializeWorkflowCards();
    addScrollAnimations();
});

// Layer Cards Expansion
function initializeLayerCards() {
    const layerCards = document.querySelectorAll('.layer-card');

    layerCards.forEach(card => {
        const header = card.querySelector('.layer-header');

        header.addEventListener('click', () => {
            // Toggle expanded class
            card.classList.toggle('expanded');

            // Smooth scroll to card if expanding
            if (card.classList.contains('expanded')) {
                setTimeout(() => {
                    card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }, 100);
            }
        });
    });
}

// Workflow Cards Expansion
function initializeWorkflowCards() {
    const workflowCards = document.querySelectorAll('.workflow-card');

    workflowCards.forEach(card => {
        const header = card.querySelector('.workflow-header');

        header.addEventListener('click', () => {
            // Close other workflow cards
            workflowCards.forEach(otherCard => {
                if (otherCard !== card) {
                    otherCard.classList.remove('expanded');
                }
            });

            // Toggle current card
            card.classList.toggle('expanded');

            // Smooth scroll to card if expanding
            if (card.classList.contains('expanded')) {
                setTimeout(() => {
                    card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }, 100);
            }
        });
    });
}

// Scroll Animations
function addScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    // Observe all major sections
    const sections = document.querySelectorAll('.layer-card, .workflow-card, .tech-stack-section');
    sections.forEach(section => {
        section.style.opacity = '0';
        section.style.transform = 'translateY(20px)';
        section.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(section);
    });
}

// Component Card Hover Effects
document.querySelectorAll('.component-card').forEach(card => {
    card.addEventListener('mouseenter', function () {
        this.style.transform = 'translateX(5px) scale(1.02)';
    });

    card.addEventListener('mouseleave', function () {
        this.style.transform = 'translateX(0) scale(1)';
    });
});

// Endpoint Card Hover Effects
document.querySelectorAll('.endpoint-card').forEach(card => {
    card.addEventListener('mouseenter', function () {
        this.style.transform = 'translateX(5px)';
        this.style.boxShadow = '0 4px 15px rgba(59, 130, 246, 0.3)';
    });

    card.addEventListener('mouseleave', function () {
        this.style.transform = 'translateX(0)';
        this.style.boxShadow = 'none';
    });
});

// Add click-to-copy functionality for API endpoints
document.querySelectorAll('.endpoint-card .path').forEach(path => {
    path.style.cursor = 'pointer';
    path.title = 'Click to copy';

    path.addEventListener('click', function (e) {
        e.stopPropagation();
        const text = this.textContent;

        navigator.clipboard.writeText(text).then(() => {
            // Show copied feedback
            const originalText = this.textContent;
            this.textContent = '✓ Copied!';
            this.style.color = '#22c55e';

            setTimeout(() => {
                this.textContent = originalText;
                this.style.color = '#93c5fd';
            }, 1500);
        }).catch(err => {
            console.error('Failed to copy:', err);
        });
    });
});

// Keyboard navigation
document.addEventListener('keydown', function (e) {
    // Press 'E' to expand all layers
    if (e.key === 'e' || e.key === 'E') {
        const allLayers = document.querySelectorAll('.layer-card');
        const allExpanded = Array.from(allLayers).every(layer => layer.classList.contains('expanded'));

        allLayers.forEach(layer => {
            if (allExpanded) {
                layer.classList.remove('expanded');
            } else {
                layer.classList.add('expanded');
            }
        });
    }

    // Press 'W' to expand all workflows
    if (e.key === 'w' || e.key === 'W') {
        const allWorkflows = document.querySelectorAll('.workflow-card');
        const allExpanded = Array.from(allWorkflows).every(workflow => workflow.classList.contains('expanded'));

        allWorkflows.forEach(workflow => {
            if (allExpanded) {
                workflow.classList.remove('expanded');
            } else {
                workflow.classList.add('expanded');
            }
        });
    }
});

// Add keyboard shortcuts info
const keyboardInfo = document.createElement('div');
keyboardInfo.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: rgba(0, 0, 0, 0.8);
    color: white;
    padding: 15px 20px;
    border-radius: 10px;
    font-size: 0.85rem;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    z-index: 1000;
`;
keyboardInfo.innerHTML = `
    <strong>⌨️ Keyboard Shortcuts:</strong><br/>
    <span style="color: #60a5fa;">E</span> - Toggle all layers<br/>
    <span style="color: #60a5fa;">W</span> - Toggle all workflows
`;
document.body.appendChild(keyboardInfo);

// Smooth scroll for flow arrows
document.querySelectorAll('.flow-arrow').forEach(arrow => {
    arrow.style.cursor = 'pointer';
    arrow.addEventListener('click', function () {
        const nextSection = this.nextElementSibling;
        if (nextSection) {
            nextSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
            nextSection.classList.add('expanded');
        }
    });
});

// Add print functionality
function printDiagram() {
    // Expand all sections before printing
    document.querySelectorAll('.layer-card, .workflow-card').forEach(card => {
        card.classList.add('expanded');
    });

    setTimeout(() => {
        window.print();
    }, 500);
}

// Add print button
const printButton = document.createElement('button');
printButton.textContent = '🖨️ Print Diagram';
printButton.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: rgba(59, 130, 246, 0.9);
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 8px;
    font-size: 1rem;
    cursor: pointer;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
    transition: all 0.3s ease;
    z-index: 1000;
`;
printButton.addEventListener('mouseenter', function () {
    this.style.background = 'rgba(59, 130, 246, 1)';
    this.style.transform = 'scale(1.05)';
});
printButton.addEventListener('mouseleave', function () {
    this.style.background = 'rgba(59, 130, 246, 0.9)';
    this.style.transform = 'scale(1)';
});
printButton.addEventListener('click', printDiagram);
document.body.appendChild(printButton);

console.log('🎨 EDAI Architecture Diagram Loaded Successfully!');
console.log('💡 Tip: Click on any layer or workflow to expand/collapse');
console.log('⌨️ Press E to toggle all layers, W to toggle all workflows');
