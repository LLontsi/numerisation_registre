/**
 * HealthChain AI - Charts Configuration
 * Advanced chart setups with medical data visualization
 */

class HealthChainCharts {
    constructor() {
        this.defaultColors = {
            primary: '#2E7D32',
            secondary: '#1976D2', 
            success: '#00C853',
            warning: '#FFC107',
            error: '#F44336',
            info: '#0288D1'
        };
        
        this.gradients = {};
        this.charts = {};
        
        this.setupChartDefaults();
    }

    setupChartDefaults() {
        // Configuration globale pour Chart.js
        Chart.defaults.font.family = "'Inter', sans-serif";
        Chart.defaults.plugins.legend.display = false;
        Chart.defaults.responsive = true;
        Chart.defaults.maintainAspectRatio = false;
    }

    createGradient(ctx, color1, color2, direction = 'vertical') {
        const gradient = direction === 'vertical' 
            ? ctx.createLinearGradient(0, 0, 0, 400)
            : ctx.createLinearGradient(0, 0, 400, 0);
            
        gradient.addColorStop(0, color1);
        gradient.addColorStop(1, color2);
        return gradient;
    }

    // === Mini Charts pour les Stats Cards ===
    createMiniChart(canvas, data, color) {
        const ctx = canvas.getContext('2d');
        
        return new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.values,
                    borderColor: color,
                    backgroundColor: this.createGradient(ctx, 
                        this.hexToRgba(color, 0.3), 
                        this.hexToRgba(color, 0.05)
                    ),
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    pointHoverBackgroundColor: color,
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2
                }]
            },
            options: {
                scales: {
                    x: { display: false },
                    y: { display: false }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        enabled: true,
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(0,0,0,0.8)',
                        titleColor: '#fff',
                        bodyColor: '#fff',
                        borderColor: color,
                        borderWidth: 1,
                        cornerRadius: 6,
                        displayColors: false
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                animation: {
                    duration: 1000,
                    easing: 'easeOutCubic'
                }
            }
        });
    }

    // === Performance OCR Chart ===
    createOCRPerformanceChart(canvas) {
        const ctx = canvas.getContext('2d');
        
        const data = {
            labels: this.generateDateLabels(30),
            datasets: [{
                label: 'Confiance OCR (%)',
                data: this.generateOCRData(30),
                borderColor: this.defaultColors.primary,
                backgroundColor: this.createGradient(ctx, 
                    this.hexToRgba(this.defaultColors.primary, 0.4),
                    this.hexToRgba(this.defaultColors.primary, 0.05)
                ),
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 6,
                pointHoverBackgroundColor: this.defaultColors.primary,
                pointHoverBorderColor: '#fff',
                pointHoverBorderWidth: 3
            }, {
                label: 'Temps de traitement (s)',
                data: this.generateProcessingTimeData(30),
                borderColor: this.defaultColors.secondary,
                backgroundColor: 'transparent',
                borderWidth: 2,
                borderDash: [5, 5],
                fill: false,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 5,
                yAxisID: 'y1'
            }]
        };

        return new Chart(ctx, {
            type: 'line',
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(0,0,0,0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#757575',
                            font: { size: 11 }
                        }
                    },
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        min: 0,
                        max: 100,
                        grid: {
                            color: 'rgba(0,0,0,0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#757575',
                            font: { size: 11 },
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        min: 0,
                        max: 10,
                        grid: {
                            drawOnChartArea: false,
                        },
                        ticks: {
                            color: '#757575',
                            font: { size: 11 },
                            callback: function(value) {
                                return value + 's';
                            }
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                        align: 'end',
                        labels: {
                            usePointStyle: true,
                            padding: 20,
                            font: { size: 12 }
                        }
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(255,255,255,0.95)',
                        titleColor: '#333',
                        bodyColor: '#666',
                        borderColor: '#ddd',
                        borderWidth: 1,
                        cornerRadius: 8,
                        padding: 12,
                        boxPadding: 4,
                        usePointStyle: true,
                        callbacks: {
                            title: function(context) {
                                return 'Date: ' + context[0].label;
                            },
                            label: function(context) {
                                if (context.datasetIndex === 0) {
                                    return 'Confiance: ' + context.parsed.y + '%';
                                } else {
                                    return 'Temps: ' + context.parsed.y + 's';
                                }
                            }
                        }
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                animation: {
                    duration: 2000,
                    easing: 'easeOutCubic'
                }
            }
        });
    }

    // === Blockchain Activity Chart ===
    createBlockchainChart(canvas) {
        const ctx = canvas.getContext('2d');
        
        const data = {
            labels: this.generateDateLabels(7),
            datasets: [{
                label: 'Blocs minés',
                data: this.generateBlockchainData(7),
                backgroundColor: [
                    this.hexToRgba(this.defaultColors.primary, 0.8),
                    this.hexToRgba(this.defaultColors.secondary, 0.8),
                    this.hexToRgba(this.defaultColors.success, 0.8),
                    this.hexToRgba(this.defaultColors.warning, 0.8),
                    this.hexToRgba(this.defaultColors.error, 0.8),
                    this.hexToRgba(this.defaultColors.info, 0.8),
                    this.hexToRgba(this.defaultColors.primary, 0.6)
                ],
                borderColor: [
                    this.defaultColors.primary,
                    this.defaultColors.secondary,
                    this.defaultColors.success,
                    this.defaultColors.warning,
                    this.defaultColors.error,
                    this.defaultColors.info,
                    this.defaultColors.primary
                ],
                borderWidth: 2,
                borderRadius: 6,
                borderSkipped: false
            }]
        };

        return new Chart(ctx, {
            type: 'bar',
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        grid: {
                            display: false
                        },
                        ticks: {
                            color: '#757575',
                            font: { size: 11 }
                        }
                    },
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: 'rgba(0,0,0,0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#757575',
                            font: { size: 11 },
                            stepSize: 1
                        }
                    }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: 'rgba(0,0,0,0.8)',
                        titleColor: '#fff',
                        bodyColor: '#fff',
                        borderColor: this.defaultColors.primary,
                        borderWidth: 1,
                        cornerRadius: 6,
                        displayColors: false,
                        callbacks: {
                            title: function(context) {
                                return context[0].label;
                            },
                            label: function(context) {
                                return context.parsed.y + ' bloc(s) miné(s)';
                            }
                        }
                    }
                },
                animation: {
                    duration: 1500,
                    easing: 'easeOutBounce'
                }
            }
        });
    }

    // === Diagnostic Distribution Chart ===
    createDiagnosticChart(canvas) {
        const ctx = canvas.getContext('2d');
        
        const data = {
            labels: ['Paludisme', 'Gastrite', 'Pneumonie', 'HTA', 'Diabète', 'Autres'],
            datasets: [{
                data: [35, 25, 15, 12, 8, 5],
                backgroundColor: [
                    this.defaultColors.primary,
                    this.defaultColors.secondary,
                    this.defaultColors.success,
                    this.defaultColors.warning,
                    this.defaultColors.error,
                    this.defaultColors.info
                ],
                borderWidth: 0,
                hoverBorderWidth: 3,
                hoverBorderColor: '#fff'
            }]
        };

        return new Chart(ctx, {
            type: 'doughnut',
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '70%',
                plugins: {
                    legend: {
                        display: true,
                        position: 'right',
                        labels: {
                            usePointStyle: true,
                            padding: 15,
                            font: { size: 12 },
                            generateLabels: function(chart) {
                                const data = chart.data;
                                return data.labels.map((label, i) => ({
                                    text: label + ' (' + data.datasets[0].data[i] + '%)',
                                    fillStyle: data.datasets[0].backgroundColor[i],
                                    strokeStyle: data.datasets[0].backgroundColor[i],
                                    pointStyle: 'circle',
                                    hidden: false,
                                    index: i
                                }));
                            }
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(255,255,255,0.95)',
                        titleColor: '#333',
                        bodyColor: '#666',
                        borderColor: '#ddd',
                        borderWidth: 1,
                        cornerRadius: 8,
                        displayColors: true,
                        callbacks: {
                            label: function(context) {
                                return context.label + ': ' + context.parsed + '%';
                            }
                        }
                    }
                },
                animation: {
                    animateRotate: true,
                    duration: 2000
                }
            }
        });
    }

    // === Data Generation Helpers ===
    generateDateLabels(days) {
        const labels = [];
        for (let i = days - 1; i >= 0; i--) {
            const date = new Date();
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString('fr-FR', { 
                month: 'short', 
                day: 'numeric' 
            }));
        }
        return labels;
    }

    generateOCRData(days) {
        // Simulation de données OCR réalistes (75-95%)
        return Array.from({ length: days }, () => {
            return Math.floor(Math.random() * 20) + 75;
        });
    }

    generateProcessingTimeData(days) {
        // Simulation de temps de traitement (1-8 secondes)
        return Array.from({ length: days }, () => {
            return Math.random() * 7 + 1;
        });
    }

    generateBlockchainData(days) {
        // Simulation de blocs minés par jour (0-5)
        return Array.from({ length: days }, () => {
            return Math.floor(Math.random() * 6);
        });
    }

    // === Utility Functions ===
    hexToRgba(hex, alpha) {
        const r = parseInt(hex.slice(1, 3), 16);
        const g = parseInt(hex.slice(3, 5), 16);
        const b = parseInt(hex.slice(5, 7), 16);
        return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    }

    updateChart(chartId, newData) {
        const chart = this.charts[chartId];
        if (chart) {
            chart.data = newData;
            chart.update('active');
        }
    }

    destroyChart(chartId) {
        const chart = this.charts[chartId];
        if (chart) {
            chart.destroy();
            delete this.charts[chartId];
        }
    }

    destroyAllCharts() {
        Object.keys(this.charts).forEach(chartId => {
            this.destroyChart(chartId);
        });
    }
}

// Initialize charts manager
window.healthChainCharts = new HealthChainCharts();

// Global chart initialization function
function initializeDashboardCharts() {
    const chartElements = {
        'registres-chart': document.getElementById('registres-chart'),
        'blockchain-chart': document.getElementById('blockchain-chart'),
        'datasets-chart': document.getElementById('datasets-chart'),
        'users-chart': document.getElementById('users-chart'),
        'ocr-performance-chart': document.getElementById('ocr-performance-chart')
    };

    Object.entries(chartElements).forEach(([id, canvas]) => {
        if (canvas) {
            let chart;
            
            switch (id) {
                case 'ocr-performance-chart':
                    chart = window.healthChainCharts.createOCRPerformanceChart(canvas);
                    break;
                default:
                    // Mini charts for stat cards
                    const data = {
                        labels: window.healthChainCharts.generateDateLabels(7),
                        values: Array.from({ length: 7 }, () => Math.floor(Math.random() * 100))
                    };
                    const colors = ['#2E7D32', '#1976D2', '#00C853', '#FF6F00'];
                    const colorIndex = Object.keys(chartElements).indexOf(id);
                    chart = window.healthChainCharts.createMiniChart(canvas, data, colors[colorIndex]);
                    break;
            }
            
            if (chart) {
                window.healthChainCharts.charts[id] = chart;
            }
        }
    });
}