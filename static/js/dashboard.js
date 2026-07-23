/**
 * Main Application Logic & API Controller - Borno Flood Watch Dashboard
 */

let currentPastPage = 1;
let currentPastSort = 'desc';
let currentPastYear = '';
let currentPastMonth = '';

let currentIncidentSort = 'desc';
let currentIncidentSearch = '';
let leafletMap = null;

document.addEventListener('DOMContentLoaded', () => {
    initDashboard();
});

async function initDashboard() {
    setupPageNavigation();
    setupEventListeners();
    setupMobileSidebarToggle();
    setupSimulatorControls();

    // Initial Data Fetching
    await loadOverviewData();
    await loadForecastData();
    await loadTrendsData('30d');
    await loadPastWeatherLog();
    await loadIncidentHistory();
    await loadAnalyticsData();
}

// 1. Single-Page Application (SPA) Page Switcher
function setupPageNavigation() {
    const navItems = document.querySelectorAll('#main-nav-menu .nav-item');
    const pages = document.querySelectorAll('.dashboard-page');
    const headerTitle = document.getElementById('active-page-header-title');

    const pageTitles = {
        'page-overview': 'Overview Dashboard',
        'page-map': 'Interactive GIS Borno Risk Map',
        'page-simulator': 'Scenario Simulator & What-If Modeler',
        'page-forecast': '7-Day Regional Forecast',
        'page-trends': 'Historical Rainfall Trends',
        'page-past': 'Past Daily Telemetry Log',
        'page-analytics': 'Analytics & Climate Insights',
        'page-history': 'Historical LGA Incident Log'
    };

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const targetPageId = item.getAttribute('data-page');

            navItems.forEach(n => n.classList.remove('active'));
            item.classList.add('active');

            pages.forEach(page => {
                if (page.id === targetPageId) {
                    page.classList.add('active');
                } else {
                    page.classList.remove('active');
                }
            });

            if (headerTitle && pageTitles[targetPageId]) {
                headerTitle.textContent = pageTitles[targetPageId];
            }

            // Lazy re-render of canvas & map on page active
            if (targetPageId === 'page-overview') {
                setTimeout(() => {
                    loadForecastData();
                    loadTrendsData('30d');
                }, 100);
            } else if (targetPageId === 'page-map') {
                setTimeout(loadLGAMapData, 150);
            } else if (targetPageId === 'page-simulator') {
                runSimulation();
            } else if (targetPageId === 'page-analytics') {
                setTimeout(loadAnalyticsData, 150);
            } else if (targetPageId === 'page-forecast') {
                setTimeout(loadForecastData, 150);
            } else if (targetPageId === 'page-trends') {
                setTimeout(() => loadTrendsData('30d'), 150);
            }
        });
    });
}

// 2. Overview Panel & Metrics
async function loadOverviewData() {
    try {
        const response = await fetch('/api/overview');
        const data = await response.json();

        if (data.status !== 'success') return;

        const risk = data.risk_assessment;
        const badgeEl = document.getElementById('risk-level-badge');
        badgeEl.textContent = `${risk.risk_level} Risk`;
        badgeEl.className = `risk-badge ${risk.badge_class}`;

        document.getElementById('risk-probability-val').textContent = `${risk.probability_percent}%`;
        document.getElementById('current-date-display').textContent = `Observation: ${data.current_date}`;

        const headlineEl = document.getElementById('risk-headline');
        const adviceEl = document.getElementById('risk-advice');

        if (risk.risk_level === 'Low') {
            headlineEl.textContent = 'Normal Regional Meteorological Status';
            adviceEl.textContent = 'Precipitation level is within safe baseline thresholds. Continue routine hydrological monitoring.';
        } else if (risk.risk_level === 'Moderate') {
            headlineEl.textContent = 'Elevated Rainfall - Heightened Monitoring Required';
            adviceEl.textContent = 'Cumulative rainfall is increasing in the Lake Chad basin. SEMA quick-response teams should verify drainage flow.';
        } else {
            headlineEl.textContent = 'HIGH FLOOD RISK WARNING - Mobilize Early Protocols';
            adviceEl.textContent = 'Extreme precipitation pattern detected. Notify NEMA/SEMA command and alert local LGAs for possible evacuations.';
        }

        if (data.model_metrics) {
            document.getElementById('model-acc-val').textContent = `${data.model_metrics.accuracy}%`;
            document.getElementById('model-auc-val').textContent = `${data.model_metrics.auc_roc}`;
            document.getElementById('model-recall-val').textContent = `${data.model_metrics.recall}%`;
        }

        const w = data.current_weather;
        document.getElementById('val-rainfall').innerHTML = `${w.rainfall_mm} <small>mm</small>`;
        document.getElementById('sub-rainfall').textContent = `Monthly Avg: ${w.monthly_avg_rainfall_mm} mm`;

        document.getElementById('val-cum-rain').innerHTML = `${w.cum_7day_rainfall_mm} <small>mm</small>`;
        document.getElementById('val-temp').innerHTML = `${w.temp_max_c} / ${w.temp_min_c} <small>°C</small>`;
        document.getElementById('val-season').textContent = w.is_wet_season ? 'Monsoon Wet Season' : 'Dry Season';

        document.getElementById('val-humidity').innerHTML = `${w.humidity_percent} <small>%</small>`;
        document.getElementById('val-wind').textContent = `Wind: ${w.wind_speed_kmh} km/h`;

    } catch (err) {
        console.error("Error loading overview data:", err);
    }
}

// 3. Leaflet GIS Map Renderer
async function loadLGAMapData() {
    try {
        const response = await fetch('/api/lga-map-data');
        const data = await response.json();

        if (data.status !== 'success' || !data.lgas) return;

        if (!leafletMap) {
            leafletMap = L.map('borno-lga-map').setView([11.85, 13.20], 8);
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                maxZoom: 18,
                attribution: '&copy; OpenStreetMap contributors | NiMet Telemetry'
            }).addTo(leafletMap);
        } else {
            leafletMap.invalidateSize();
        }

        data.lgas.forEach(lga => {
            const markerColor = lga.risk_level === 'High' ? '#ef4444' : (lga.risk_level === 'Moderate' ? '#f59e0b' : '#22c55e');

            const circle = L.circleMarker([lga.lat, lga.lng], {
                radius: 12,
                fillColor: markerColor,
                color: '#ffffff',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.85
            }).addTo(leafletMap);

            const popupContent = `
                <div style="padding: 4px; font-family: var(--font-body);">
                    <h4 style="margin: 0 0 4px 0; color: #fff; font-size: 1rem;">${lga.name} LGA</h4>
                    <span style="display:inline-block; padding: 2px 8px; border-radius: 12px; font-size:0.75rem; font-weight:bold; background:${markerColor}; color:#fff;">${lga.risk_level} Risk (${lga.probability_percent}%)</span>
                    <p style="margin: 8px 0 0 0; font-size: 0.8rem; color: #cbd5e1;">
                        <strong>Historical Incidents:</strong> ${lga.incident_count}<br>
                        <strong>Displaced Population:</strong> ${lga.displaced_persons.toLocaleString()} persons
                    </p>
                </div>
            `;
            circle.bindPopup(popupContent);
        });

    } catch (err) {
        console.error("Error loading map data:", err);
    }
}

// 4. Interactive Scenario Simulator
function setupSimulatorControls() {
    const rangeRain = document.getElementById('sim-range-rain');
    const rangeCum7 = document.getElementById('sim-range-cum7');
    const rangeLag14 = document.getElementById('sim-range-lag14');
    const rangeHum = document.getElementById('sim-range-hum');
    const seasonSelect = document.getElementById('sim-season-select');

    const labelRain = document.getElementById('sim-val-rain');
    const labelCum7 = document.getElementById('sim-val-cum7');
    const labelLag14 = document.getElementById('sim-val-lag14');
    const labelHum = document.getElementById('sim-val-hum');

    const updateAndRun = (val, label, unit) => {
        if (label) label.textContent = `${val} ${unit}`;
        runSimulation();
    };

    rangeRain.addEventListener('input', (e) => updateAndRun(e.target.value, labelRain, 'mm'));
    rangeCum7.addEventListener('input', (e) => updateAndRun(e.target.value, labelCum7, 'mm'));
    rangeLag14.addEventListener('input', (e) => updateAndRun(e.target.value, labelLag14, 'mm'));
    rangeHum.addEventListener('input', (e) => updateAndRun(e.target.value, labelHum, '%'));
    seasonSelect.addEventListener('change', () => runSimulation());

    const runBtn = document.getElementById('btn-run-simulation');
    runBtn.addEventListener('click', (e) => {
        e.preventDefault();
        runSimulation();
    });

    // Initial calculation run
    runSimulation();
}

async function runSimulation() {
    const rainfall_mm = parseFloat(document.getElementById('sim-range-rain').value);
    const rain_7d_cum = parseFloat(document.getElementById('sim-range-cum7').value);
    const rain_14d_lag = parseFloat(document.getElementById('sim-range-lag14').value);
    const humidity_percent = parseFloat(document.getElementById('sim-range-hum').value);
    const is_wet_season = intVal(document.getElementById('sim-season-select').value);

    const statusLabel = document.getElementById('sim-status-label');
    if (statusLabel) statusLabel.textContent = 'Calculating ML Inference...';

    try {
        const response = await fetch('/api/simulate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                rainfall_mm,
                rain_7d_cum,
                rain_14d_lag,
                humidity_percent,
                is_wet_season
            })
        });

        const data = await response.json();
        if (data.status !== 'success') return;

        const res = data.simulation_result;
        const badgeEl = document.getElementById('sim-badge');
        badgeEl.textContent = `${res.risk_level} Risk`;
        badgeEl.className = `risk-badge ${res.badge_class}`;

        document.getElementById('sim-prob-display').textContent = `${res.probability_percent}%`;
        document.getElementById('sim-rec-title').textContent = `${res.risk_level.toUpperCase()} RISK SIMULATED STATUS`;
        document.getElementById('sim-rec-text').textContent = res.recommendation;

        if (statusLabel) statusLabel.textContent = 'Updated: Just Now';

    } catch (err) {
        console.error("Simulation error:", err);
        if (statusLabel) statusLabel.textContent = 'Simulation Error';
    }
}

function intVal(v) { return parseInt(v, 10); }

// 5. 7-Day Forecast & Trends
async function loadForecastData() {
    try {
        const response = await fetch('/api/forecast');
        const data = await response.json();

        if (data.status === 'success' && data.days) {
            renderForecastChart('forecastChart', data.days);
            renderForecastChart('overviewForecastChart', data.days);
        }
    } catch (err) {
        console.error("Error loading forecast data:", err);
    }
}

async function loadTrendsData(range) {
    try {
        const response = await fetch(`/api/rainfall-trends?range=${range}`);
        const data = await response.json();

        if (data.status === 'success') {
            renderTrendsChart('trendsChart', data);
            renderTrendsChart('overviewTrendsChart', data);
        }
    } catch (err) {
        console.error("Error loading trends data:", err);
    }
}

// 6. Past Weather Log & Incident Log
async function loadPastWeatherLog() {
    try {
        const params = new URLSearchParams({
            page: currentPastPage,
            sort: currentPastSort,
            limit: 15
        });

        if (currentPastYear) params.append('year', currentPastYear);
        if (currentPastMonth) params.append('month', currentPastMonth);

        const response = await fetch(`/api/past-weather-log?${params.toString()}`);
        const data = await response.json();

        const tbody = document.getElementById('past-weather-table-body');
        if (!data.records || data.records.length === 0) {
            tbody.innerHTML = `<tr><td colspan="8" class="text-center py-4">No weather records found for the selected filter criteria.</td></tr>`;
            document.getElementById('past-weather-pagination-info').textContent = 'Page 0 of 0 (0 Total)';
            document.getElementById('btn-past-prev').disabled = true;
            document.getElementById('btn-past-next').disabled = true;
            return;
        }

        tbody.innerHTML = data.records.map(row => `
            <tr>
                <td><strong>${row.date}</strong></td>
                <td>${row.rainfall_mm} mm</td>
                <td><strong>${row.cum_7day_rainfall_mm} mm</strong></td>
                <td>${row.temp_max_c}° / ${row.temp_min_c}° C</td>
                <td>${row.humidity_percent}%</td>
                <td><small class="pill">${row.is_wet_season ? 'Wet Monsoon' : 'Dry Season'}</small></td>
                <td><span class="risk-badge ${row.badge_class}" style="font-size:0.75rem; padding:0.2rem 0.6rem;">${row.risk_level} Risk</span></td>
                <td><strong>${row.flood_probability_percent}%</strong></td>
            </tr>
        `).join('');

        document.getElementById('past-weather-pagination-info').textContent = 
            `Page ${data.page} of ${data.total_pages} (${data.count.toLocaleString()} Total Observations)`;

        document.getElementById('btn-past-prev').disabled = data.page <= 1;
        document.getElementById('btn-past-next').disabled = data.page >= data.total_pages;

        const sortIcon = document.getElementById('icon-sort-past-date');
        if (sortIcon) {
            sortIcon.className = currentPastSort === 'desc' ? 'fa-solid fa-arrow-down' : 'fa-solid fa-arrow-up';
        }

    } catch (err) {
        console.error("Error loading past weather log:", err);
    }
}

async function loadIncidentHistory() {
    try {
        const params = new URLSearchParams({ sort: currentIncidentSort });
        if (currentIncidentSearch) params.append('search', currentIncidentSearch);

        const response = await fetch(`/api/history?${params.toString()}`);
        const data = await response.json();

        const tbody = document.getElementById('incidents-table-body');
        if (!data.incidents || data.incidents.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="text-center py-4">No historical flood incidents match your search query.</td></tr>`;
            return;
        }

        tbody.innerHTML = data.incidents.map(item => `
            <tr>
                <td><strong>${item.date}</strong></td>
                <td><i class="fa-solid fa-location-dot"></i> ${escapeHtml(item.lga_name)}</td>
                <td>${item.displaced_persons.toLocaleString()} persons</td>
                <td>${item.preceding_rainfall_mm} mm</td>
                <td><span class="badge-sev ${item.severity_level}">${item.severity_level}</span></td>
                <td>${escapeHtml(item.summary)}</td>
            </tr>
        `).join('');

    } catch (err) {
        console.error("Error loading incident history:", err);
    }
}

async function loadAnalyticsData() {
    try {
        const response = await fetch('/api/analytics');
        const data = await response.json();

        if (data.status === 'success') {
            if (data.lga_breakdown) {
                renderLGAImpactChart('lgaImpactChart', data.lga_breakdown);
            }
            if (data.monthly_profile) {
                renderMonthlyProfileChart('monthlyProfileChart', data.monthly_profile);
            }
        }
    } catch (err) {
        console.error("Error loading analytics data:", err);
    }
}

// 7. Event Listeners Setup
function setupEventListeners() {
    const btnToggles = document.querySelectorAll('.btn-toggle');
    btnToggles.forEach(btn => {
        btn.addEventListener('click', (e) => {
            btnToggles.forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            const range = e.target.getAttribute('data-range');
            loadTrendsData(range);
        });
    });

    const sortSelect = document.getElementById('past-weather-sort-select');
    const yearSelect = document.getElementById('past-weather-year-select');
    const monthSelect = document.getElementById('past-weather-month-select');
    const thSortDate = document.getElementById('th-sort-past-date');

    sortSelect.addEventListener('change', (e) => {
        currentPastSort = e.target.value;
        currentPastPage = 1;
        loadPastWeatherLog();
    });

    thSortDate.addEventListener('click', () => {
        currentPastSort = currentPastSort === 'desc' ? 'asc' : 'desc';
        sortSelect.value = currentPastSort;
        currentPastPage = 1;
        loadPastWeatherLog();
    });

    yearSelect.addEventListener('change', (e) => {
        currentPastYear = e.target.value;
        currentPastPage = 1;
        loadPastWeatherLog();
    });

    monthSelect.addEventListener('change', (e) => {
        currentPastMonth = e.target.value;
        currentPastPage = 1;
        loadPastWeatherLog();
    });

    document.getElementById('btn-past-prev').addEventListener('click', () => {
        if (currentPastPage > 1) {
            currentPastPage--;
            loadPastWeatherLog();
        }
    });

    document.getElementById('btn-past-next').addEventListener('click', () => {
        currentPastPage++;
        loadPastWeatherLog();
    });

    const incidentSortSelect = document.getElementById('incident-sort-select');
    incidentSortSelect.addEventListener('change', (e) => {
        currentIncidentSort = e.target.value;
        loadIncidentHistory();
    });

    const searchInput = document.getElementById('incident-search-input');
    let debounceTimer;
    searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            currentIncidentSearch = e.target.value;
            loadIncidentHistory();
        }, 300);
    });

    const modal = document.getElementById('help-modal');
    const helpBtn = document.getElementById('btn-help-modal');
    const closeBtn = document.getElementById('btn-close-modal');
    const gotItBtn = document.getElementById('btn-modal-gotit');

    helpBtn.addEventListener('click', () => modal.classList.add('active'));
    closeBtn.addEventListener('click', () => modal.classList.remove('active'));
    gotItBtn.addEventListener('click', () => modal.classList.remove('active'));
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('active');
    });
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>"']/g, function(m) {
        return {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        }[m];
    });
}


// Mobile Sidebar Drawer Controller
function setupMobileSidebarToggle() {
    const toggleBtn = document.getElementById('btn-mobile-sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    const overlay = document.getElementById('sidebar-overlay');
    const navItems = document.querySelectorAll('#main-nav-menu .nav-item');

    if (!toggleBtn || !sidebar || !overlay) return;

    function openSidebar() {
        sidebar.classList.add('mobile-open');
        overlay.classList.add('active');
        toggleBtn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
    }

    function closeSidebar() {
        sidebar.classList.remove('mobile-open');
        overlay.classList.remove('active');
        toggleBtn.innerHTML = '<i class="fa-solid fa-bars"></i>';
    }

    toggleBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (sidebar.classList.contains('mobile-open')) {
            closeSidebar();
        } else {
            openSidebar();
        }
    });

    overlay.addEventListener('click', closeSidebar);

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            if (window.innerWidth <= 1024) {
                closeSidebar();
            }
        });
    });
}
