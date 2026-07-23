/**
 * Chart.js Builder Module for Borno Flood Watch Dashboard
 */

let forecastChartInstances = {};
let trendsChartInstances = {};
let lgaChartInstance = null;
let monthlyChartInstance = null;

function getTrafficLightColor(prob) {
    if (prob < 30) return 'rgba(34, 197, 94, 0.85)';
    if (prob <= 60) return 'rgba(245, 158, 11, 0.85)';
    return 'rgba(239, 68, 68, 0.85)';
}

function getTrafficLightBorder(prob) {
    if (prob < 30) return '#22c55e';
    if (prob <= 60) return '#f59e0b';
    return '#ef4444';
}

function renderForecastChart(canvasId, forecastDays) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const ctx = canvas.getContext('2d');
    
    if (!forecastDays || !Array.isArray(forecastDays)) return;
    const labels = forecastDays.map(d => `${d.day_name} (${d.date ? d.date.slice(5) : ''})`);
    const probabilities = forecastDays.map(d => d.flood_probability_percent);
    const barColors = probabilities.map(p => getTrafficLightColor(p));
    const borderColors = probabilities.map(p => getTrafficLightBorder(p));

    if (forecastChartInstances[canvasId]) {
        forecastChartInstances[canvasId].destroy();
    }

    forecastChartInstances[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Flood Probability (%)',
                data: probabilities,
                backgroundColor: barColors,
                borderColor: borderColors,
                borderWidth: 2,
                borderRadius: 8,
                barThickness: 32
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const val = context.raw;
                            let risk = val < 30 ? 'Low' : (val <= 60 ? 'Moderate' : 'High');
                            return ` Flood Risk: ${val}% (${risk} Level)`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    ticks: {
                        color: '#94a3b8',
                        callback: function(value) { return value + '%'; }
                    }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });

    setTimeout(() => {
        if (forecastChartInstances[canvasId]) {
            forecastChartInstances[canvasId].resize();
        }
    }, 100);

    return forecastChartInstances[canvasId];
}

function renderTrendsChart(canvasId, trendsData) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const ctx = canvas.getContext('2d');
    
    if (!trendsData || !trendsData.dates) return;
    const labels = trendsData.dates;
    const dailyRain = trendsData.daily_rainfall_mm;
    const cum7dRain = trendsData.cumulative_7d_rainfall_mm;
    const avgBaseline = trendsData.wet_season_historical_avg_mm || 12.5;

    const baselineSeries = new Array(labels.length).fill(avgBaseline);

    if (trendsChartInstances[canvasId]) {
        trendsChartInstances[canvasId].destroy();
    }

    trendsChartInstances[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: '7-Day Cum. Rainfall (mm)',
                    data: cum7dRain,
                    borderColor: '#0ea5e9',
                    backgroundColor: 'rgba(14, 165, 233, 0.12)',
                    fill: true,
                    tension: 0.35,
                    borderWidth: 2.5,
                    pointRadius: labels.length > 90 ? 0 : 3
                },
                {
                    label: 'Daily Precipitation (mm)',
                    data: dailyRain,
                    borderColor: '#14b8a6',
                    backgroundColor: 'rgba(20, 184, 166, 0.6)',
                    type: 'bar',
                    barThickness: labels.length > 90 ? 2 : 6
                },
                {
                    label: `Historical Wet-Season Avg (${avgBaseline}mm)`,
                    data: baselineSeries,
                    borderColor: '#f59e0b',
                    borderDash: [6, 6],
                    borderWidth: 1.8,
                    pointRadius: 0,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: { color: '#cbd5e1', font: { size: 11 } }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ` ${context.dataset.label}: ${context.raw} mm`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    ticks: {
                        color: '#94a3b8',
                        callback: function(value) { return value + ' mm'; }
                    }
                },
                x: {
                    grid: { display: false },
                    ticks: {
                        color: '#94a3b8',
                        maxTicksLimit: 12
                    }
                }
            }
        }
    });

    setTimeout(() => {
        if (trendsChartInstances[canvasId]) {
            trendsChartInstances[canvasId].resize();
        }
    }, 100);

    return trendsChartInstances[canvasId];
}

// 3. Render LGA Flood Incident Breakdown Chart
function renderLGAImpactChart(canvasId, lgaStats) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const ctx = canvas.getContext('2d');

    if (!lgaStats || !Array.isArray(lgaStats)) return;
    const labels = lgaStats.map(item => item.lga_name);
    const incidentCounts = lgaStats.map(item => item.incident_count);

    if (lgaChartInstance) {
        lgaChartInstance.destroy();
    }

    lgaChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Recorded Flood Events',
                data: incidentCounts,
                backgroundColor: 'rgba(14, 165, 233, 0.75)',
                borderColor: '#0ea5e9',
                borderWidth: 1.5,
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ` Incidents Logged: ${context.raw}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    ticks: { color: '#94a3b8', stepSize: 1 }
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#cbd5e1' }
                }
            }
        }
    });

    setTimeout(() => {
        if (lgaChartInstance) lgaChartInstance.resize();
    }, 100);

    return lgaChartInstance;
}

// 4. Render Monthly Climatological Profile Chart
function renderMonthlyProfileChart(canvasId, monthlyStats) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const ctx = canvas.getContext('2d');

    if (!monthlyStats || !monthlyStats.months) return;

    if (monthlyChartInstance) {
        monthlyChartInstance.destroy();
    }

    monthlyChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: monthlyStats.months,
            datasets: [
                {
                    label: 'Avg Rainfall (mm)',
                    data: monthlyStats.rainfall,
                    borderColor: '#14b8a6',
                    backgroundColor: 'rgba(20, 184, 166, 0.25)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2.5,
                    yAxisID: 'y'
                },
                {
                    label: 'Avg Relative Humidity (%)',
                    data: monthlyStats.humidity,
                    borderColor: '#a855f7',
                    backgroundColor: 'transparent',
                    borderDash: [5, 5],
                    tension: 0.4,
                    borderWidth: 2,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: { color: '#cbd5e1', font: { size: 11 } }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    ticks: { color: '#14b8a6', callback: function(val) { return val + ' mm'; } }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    beginAtZero: true,
                    max: 100,
                    grid: { drawOnChartArea: false },
                    ticks: { color: '#a855f7', callback: function(val) { return val + '%'; } }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });

    setTimeout(() => {
        if (monthlyChartInstance) monthlyChartInstance.resize();
    }, 100);

    return monthlyChartInstance;
}
