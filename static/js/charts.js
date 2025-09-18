// Chart.js configurations and functions for AEO Optimizer

// Chart.js default configuration
Chart.defaults.color = '#ffffff';
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';
Chart.defaults.backgroundColor = 'rgba(13, 110, 253, 0.1)';

// Color palette for charts
const chartColors = {
    primary: '#0d6efd',
    success: '#198754',
    info: '#0dcaf0',
    warning: '#ffc107',
    danger: '#dc3545',
    secondary: '#6c757d',
    light: '#f8f9fa',
    dark: '#212529'
};

const engineColors = {
    openai: '#10a37f',
    anthropic: '#ff6b35',
    gemini: '#4285f4',
    groq: '#9333ea',
    grok: '#1da1f2',
    mistral: '#ff7f00',
    llama: '#8b5cf6'
};

// Multi-Brand Visibility Trend Chart (Enhanced Format)
function loadVisibilityTrendChart(period = 30, multiBrandData = null) {
    const ctx = document.getElementById('visibilityTrendChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (window.visibilityChart) {
        window.visibilityChart.destroy();
    }

    // Enhanced multi-brand format
    if (multiBrandData && multiBrandData.brands) {
        // Enhanced brand color system with fallback colors
        const predefinedBrandColors = {
            'primary': chartColors.primary,
            'Nike': '#dc3545',
            'Puma': '#fd7e14', 
            'Under Armour': '#6f42c1',
            'New Balance': '#20c997',
            'Reebok': '#17a2b8',
            'ASICS': '#ffc107',
            'Adidas': chartColors.primary,
            'Samsung': '#1428a0',
            'Apple': '#007aff',
            'Sony': '#0080ff',
            'LG': '#a50034',
            'Panasonic': '#0066cc',
            'Philips': '#0066b2',
            'Bosch': '#ff0000',
            'Siemens': '#009999',
            'Whirlpool': '#004990',
            'Haier': '#005aaa',
            'Electrolux': '#e60000',
            'Kenwood': '#0066cc'
        };
        
        const fallbackColors = [
            '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
            '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#8e44ad',
            '#c0392b', '#27ae60', '#2980b9', '#f1c40f', '#d35400'
        ];
        
        const getBrandColor = (brandName, index) => {
            if (predefinedBrandColors[brandName]) {
                return predefinedBrandColors[brandName];
            }
            return fallbackColors[index % fallbackColors.length];
        };
        
        const datasets = [];
        Object.entries(multiBrandData.brands).forEach(([brandName, scores], index) => {
            const isPrimary = brandName === multiBrandData.primaryBrand || index === 0;
            const color = getBrandColor(brandName, index);
            
            datasets.push({
                label: brandName,
                data: scores,
                borderColor: color,
                backgroundColor: color + '20',
                borderWidth: isPrimary ? 3 : 2,
                fill: false,
                tension: 0.4,
                pointBackgroundColor: color,
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: isPrimary ? 5 : 4,
                pointHoverRadius: isPrimary ? 7 : 6
            });
        });
        
        window.visibilityChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: multiBrandData.dates,
                datasets: datasets
            },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#ffffff',
                            bodyColor: '#ffffff',
                            borderColor: chartColors.primary,
                            borderWidth: 1
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            max: 100,
                            grid: {
                                color: 'rgba(255, 255, 255, 0.1)'
                            },
                            ticks: {
                                callback: function(value) {
                                    return value + '%';
                                }
                            }
                        }
                    },
                    interaction: {
                        intersect: false,
                        mode: 'index'
                    }
                }
            });
}

// Engine Comparison Chart
function loadEngineComparisonChart() {
    const ctx = document.getElementById('engineComparisonChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (window.engineChart) {
        window.engineChart.destroy();
    }

    fetch('/api/chart_data/engine_comparison')
        .then(response => response.json())
        .then(data => {
            const colors = data.labels.map(engine => engineColors[engine.toLowerCase()] || chartColors.secondary);
            
            window.engineChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: data.labels.map(label => label.charAt(0).toUpperCase() + label.slice(1)),
                    datasets: [{
                        data: data.data,
                        backgroundColor: colors,
                        borderColor: colors.map(color => color + '80'),
                        borderWidth: 2,
                        hoverOffset: 10
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 20,
                                usePointStyle: true,
                                pointStyle: 'circle'
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#ffffff',
                            bodyColor: '#ffffff',
                            borderColor: chartColors.primary,
                            borderWidth: 1,
                            callbacks: {
                                label: function(context) {
                                    return context.label + ': ' + context.parsed + '%';
                                }
                            }
                        }
                    }
                }
            });
        })
        .catch(error => {
            console.error('Error loading engine comparison chart:', error);
            ctx.parentElement.innerHTML = '<div class="text-center text-muted p-4">Error loading chart data</div>';
        });
}

// Brand Mentions Distribution Chart
function loadMentionsDistributionChart() {
    const ctx = document.getElementById('mentionsDistributionChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (window.mentionsChart) {
        window.mentionsChart.destroy();
    }

    fetch('/api/chart_data/mentions_distribution')
        .then(response => response.json())
        .then(data => {
            // Use dynamic brand colors for bar chart
            const brandColors = [
                '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
                '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#8e44ad',
                '#c0392b', '#27ae60', '#2980b9', '#f1c40f', '#d35400'
            ];
            const colors = data.labels.map((label, index) => brandColors[index % brandColors.length]);

            window.mentionsChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: 'Mentions',
                        data: data.data,
                        backgroundColor: colors.slice(0, data.labels.length),
                        borderColor: colors.slice(0, data.labels.length),
                        borderWidth: 1,
                        borderRadius: 4,
                        borderSkipped: false
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#ffffff',
                            bodyColor: '#ffffff',
                            borderColor: chartColors.primary,
                            borderWidth: 1
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(255, 255, 255, 0.1)'
                            },
                            ticks: {
                                stepSize: 1
                            }
                        }
                    }
                }
            });
        })
        .catch(error => {
            console.error('Error loading mentions distribution chart:', error);
            ctx.parentElement.innerHTML = '<div class="text-center text-muted p-4">Error loading chart data</div>';
        });
}

// Query Success Rate Chart
function loadSuccessRateChart() {
    const ctx = document.getElementById('successRateChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (window.successChart) {
        window.successChart.destroy();
    }

    // Calculate success rate from page data (if available)
    // This is a simplified version - in a real app, you'd fetch this data
    const successData = {
        successful: 85,
        failed: 15
    };

    window.successChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Successful', 'Failed'],
            datasets: [{
                data: [successData.successful, successData.failed],
                backgroundColor: [chartColors.success, chartColors.danger],
                borderColor: [chartColors.success, chartColors.danger],
                borderWidth: 2,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: chartColors.primary,
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + context.parsed + '%';
                        }
                    }
                }
            },
            cutout: '60%'
        }
    });
}

// Utility function to format numbers
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// Utility function to generate gradient
function createGradient(ctx, colorStart, colorEnd) {
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, colorStart);
    gradient.addColorStop(1, colorEnd);
    return gradient;
}

// Responsive chart handling
function handleChartResize() {
    const charts = [window.visibilityChart, window.engineChart, window.mentionsChart, window.successChart];
    charts.forEach(chart => {
        if (chart) {
            chart.resize();
        }
    });
}

// Listen for window resize
window.addEventListener('resize', handleChartResize);

// Multi-Brand Chart Utility Function (Standard Format)
function createMultiBrandTrendChart(canvasId, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    // Use the same enhanced brand color system
    const predefinedBrandColors = {
        'Adidas': '#0d6efd',
        'Nike': '#dc3545',
        'Puma': '#fd7e14',
        'Under Armour': '#6f42c1',
        'New Balance': '#20c997',
        'Reebok': '#17a2b8',
        'ASICS': '#ffc107',
        'Converse': '#e83e8c',
        'Samsung': '#1428a0',
        'Apple': '#007aff',
        'Sony': '#0080ff',
        'LG': '#a50034',
        'Panasonic': '#0066cc',
        'Philips': '#0066b2',
        'Bosch': '#ff0000',
        'Siemens': '#009999',
        'Whirlpool': '#004990',
        'Haier': '#005aaa',
        'Electrolux': '#e60000',
        'Kenwood': '#0066cc'
    };
    
    const fallbackColors = [
        '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
        '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#8e44ad',
        '#c0392b', '#27ae60', '#2980b9', '#f1c40f', '#d35400'
    ];
    
    const getBrandColor = (brandName, index) => {
        if (predefinedBrandColors[brandName]) {
            return predefinedBrandColors[brandName];
        }
        return fallbackColors[index % fallbackColors.length];
    };

    const datasets = [];
    Object.entries(data.brands).forEach(([brandName, scores], index) => {
        const isPrimary = brandName === data.primaryBrand || index === 0;
        const color = getBrandColor(brandName, index);
        
        datasets.push({
            label: brandName,
            data: scores,
            borderColor: color,
            backgroundColor: color + '20',
            borderWidth: isPrimary ? 3 : 2,
            fill: false,
            tension: 0.4,
            pointBackgroundColor: color,
            pointBorderColor: '#ffffff',
            pointBorderWidth: 2,
            pointRadius: isPrimary ? 5 : 4,
            pointHoverRadius: isPrimary ? 7 : 6
        });
    });

    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.dates,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: chartColors.primary,
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return context.dataset.label + ': ' + context.parsed.y.toFixed(1) + '%';
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    }
                },
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            },
            ...options
        }
    });
}

// Export functions for global use
window.loadVisibilityTrendChart = loadVisibilityTrendChart;
window.loadEngineComparisonChart = loadEngineComparisonChart;
window.loadMentionsDistributionChart = loadMentionsDistributionChart;
window.loadSuccessRateChart = loadSuccessRateChart;
window.createMultiBrandTrendChart = createMultiBrandTrendChart;
