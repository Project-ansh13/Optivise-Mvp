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
    grok: '#1da1f2',
    mistral: '#ff7f00',
    llama: '#8b5cf6'
};

// Visibility Trend Chart
function loadVisibilityTrendChart(period = 30) {
    const ctx = document.getElementById('visibilityTrendChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (window.visibilityChart) {
        window.visibilityChart.destroy();
    }

    fetch(`/api/chart_data/visibility_trend?period=${period}`)
        .then(response => response.json())
        .then(data => {
            window.visibilityChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: 'Average Visibility Score',
                        data: data.data,
                        borderColor: chartColors.primary,
                        backgroundColor: chartColors.primary + '20',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: chartColors.primary,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 5,
                        pointHoverRadius: 7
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
        })
        .catch(error => {
            console.error('Error loading visibility trend chart:', error);
            ctx.parentElement.innerHTML = '<div class="text-center text-muted p-4">Error loading chart data</div>';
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
            const colors = data.labels.map(engine => engineColors[engine] || chartColors.secondary);
            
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
            const colors = [
                chartColors.primary,
                chartColors.success,
                chartColors.info,
                chartColors.warning,
                chartColors.danger,
                chartColors.secondary
            ];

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

// Export functions for global use
window.loadVisibilityTrendChart = loadVisibilityTrendChart;
window.loadEngineComparisonChart = loadEngineComparisonChart;
window.loadMentionsDistributionChart = loadMentionsDistributionChart;
window.loadSuccessRateChart = loadSuccessRateChart;
