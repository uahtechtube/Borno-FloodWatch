import os

def update_index_html():
    file_path = 'static/index.html'
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find body start and auth modal start
    body_start = content.find('<body>')
    overview_start = content.find('<!-- PAGE 1: OVERVIEW DASHBOARD -->')
    auth_modal_start = content.find('<!-- Authentication Modal (Login / Sign Up) -->')

    if body_start == -1 or overview_start == -1 or auth_modal_start == -1:
        print("Error: Could not locate section markers in index.html")
        return

    head_part = content[:body_start]
    dashboard_pages = content[overview_start:auth_modal_start]
    tail_part = content[auth_modal_start:]

    # Ensure page-overview has class="dashboard-page active" by default inside dashboard view
    dashboard_pages = dashboard_pages.replace(
        '<div class="dashboard-page" id="page-overview">',
        '<div class="dashboard-page active" id="page-overview">'
    )

    new_body = '''<body>
    <!-- STANDALONE FULL-PAGE LANDING VIEW (Outside Dashboard Shell) -->
    <div id="app-view-landing" class="landing-standalone-view">
        <!-- Standalone Landing Top Header -->
        <header class="landing-nav-header">
            <div class="landing-brand">
                <div class="brand-icon"><i class="fa-solid fa-cloud-showers-water"></i></div>
                <div class="brand-text">
                    <h2>Borno FloodWatch</h2>
                    <span>Predictive Early Warning Platform</span>
                </div>
            </div>
            <nav class="landing-nav-links">
                <a href="#hero-section" class="landing-link">Overview</a>
                <a href="#features-section" class="landing-link">Capabilities</a>
                <a href="#stats-section" class="landing-link">Climatology Data</a>
                <a href="#demo-section" class="landing-link">Agency Demo</a>
            </nav>
            <div class="landing-header-actions">
                <div id="user-profile-badge-landing" class="user-auth-badge">
                    <button type="button" class="btn btn-outline btn-open-auth-modal-trigger" id="btn-landing-login-top">
                        <i class="fa-solid fa-right-to-bracket"></i> Sign In
                    </button>
                </div>
                <button type="button" class="btn btn-primary" id="btn-launch-dashboard-top">
                    <i class="fa-solid fa-gauge-high"></i> Launch Dashboard <i class="fa-solid fa-arrow-right"></i>
                </button>
            </div>
        </header>

        <main class="landing-main-container">
            <!-- Hero Section -->
            <section class="landing-hero-card" id="hero-section">
                <div class="hero-content">
                    <div class="hero-badge">
                        <span class="pulse-dot"></span>
                        <span>Borno State Early Warning Intelligence</span>
                    </div>
                    <h1 class="hero-title">Predictive Regional Flood Forecasting Platform</h1>
                    <p class="hero-subtitle">
                        Empowering SEMA, NEMA, and emergency response teams across Borno State with 13+ years of meteorological telemetry, satellite ERA5 reanalysis data, and Machine Learning predictive flood hazard classification.
                    </p>
                    <div class="hero-actions">
                        <button type="button" class="btn btn-primary btn-lg" id="btn-launch-dashboard-hero">
                            <i class="fa-solid fa-gauge-high"></i> Enter Forecasting Dashboard
                        </button>
                        <button type="button" class="btn btn-outline btn-lg" id="btn-landing-login-hero">
                            <i class="fa-solid fa-user-lock"></i> Agency Sign In
                        </button>
                    </div>
                </div>
                <div class="hero-visual">
                    <div class="hero-metric-card">
                        <div class="metric-icon"><i class="fa-solid fa-brain"></i></div>
                        <div class="metric-info">
                            <span class="label">ML Classification Engine</span>
                            <strong class="value">Gradient Boosting v1.0</strong>
                            <small class="sub">98.06% Evaluation Accuracy</small>
                        </div>
                    </div>
                    <div class="hero-metric-card accent">
                        <div class="metric-icon"><i class="fa-solid fa-cloud-showers-heavy"></i></div>
                        <div class="metric-info">
                            <span class="label">Latest Observation Telemetry</span>
                            <strong class="value">July 20, 2026</strong>
                            <small class="sub">4,949 Daily Records Analyzed</small>
                        </div>
                    </div>
                </div>
            </section>

            <!-- Core Capabilities Grid -->
            <section class="landing-section" id="features-section">
                <div class="section-header text-center">
                    <h2>Core Early Warning Capabilities</h2>
                    <p class="subtitle">Designed for SEMA/NEMA Disaster Agents, Community Leaders, and Hydrologists</p>
                </div>
                <div class="features-grid">
                    <div class="feature-card" data-target="page-overview">
                        <div class="feature-icon"><i class="fa-solid fa-shield-halved"></i></div>
                        <h3>Real-Time Risk Classification</h3>
                        <p>Traffic-light early warning indicators (Low, Moderate, High) derived from 7-day cumulative rainfall thresholds and soil saturation lag.</p>
                        <span class="feature-link">Open Overview Dashboard <i class="fa-solid fa-arrow-right"></i></span>
                    </div>
                    <div class="feature-card" data-target="page-forecast">
                        <div class="feature-icon"><i class="fa-solid fa-calendar-week"></i></div>
                        <h3>7-Day Regional Forecast</h3>
                        <p>Projected hydrological hazard probabilities across upcoming days to enable pre-emptive emergency evacuations.</p>
                        <span class="feature-link">View 7-Day Forecast <i class="fa-solid fa-arrow-right"></i></span>
                    </div>
                    <div class="feature-card" data-target="page-map">
                        <div class="feature-icon"><i class="fa-solid fa-map-location-dot"></i></div>
                        <h3>GIS Spatial Risk Map</h3>
                        <p>Interactive OpenStreetMap geospatial viewer mapping localized vulnerability across Maiduguri, Jere, Bama, Monguno, and 10 LGAs.</p>
                        <span class="feature-link">Open GIS Risk Map <i class="fa-solid fa-arrow-right"></i></span>
                    </div>
                    <div class="feature-card" data-target="page-simulator">
                        <div class="feature-icon"><i class="fa-solid fa-sliders"></i></div>
                        <h3>What-If Scenario Simulator</h3>
                        <p>Interactive hydrological modeling tool allowing analysts to simulate custom precipitation events and test emergency thresholds.</p>
                        <span class="feature-link">Run Simulator <i class="fa-solid fa-arrow-right"></i></span>
                    </div>
                </div>
            </section>

            <!-- Quantitative Impact Metrics Bar -->
            <section class="landing-stats-bar" id="stats-section">
                <div class="stat-item">
                    <strong class="stat-num">4,949+</strong>
                    <span class="stat-label">Daily Weather Telemetry Logs</span>
                </div>
                <div class="stat-item">
                    <strong class="stat-num">10</strong>
                    <span class="stat-label">Borno State LGAs Covered</span>
                </div>
                <div class="stat-item">
                    <strong class="stat-num">98.1%</strong>
                    <span class="stat-label">ML Model Classification Accuracy</span>
                </div>
                <div class="stat-item">
                    <strong class="stat-num">13 Years</strong>
                    <span class="stat-label">NiMet & ERA5 Climatological Baseline</span>
                </div>
            </section>

            <!-- Quick Demo Evaluation Row -->
            <section class="landing-demo-box" id="demo-section">
                <div class="demo-box-content">
                    <h3><i class="fa-solid fa-key"></i> Quick Evaluation - 1-Click Demo Sign In</h3>
                    <p>Select a pre-seeded persona account below to test agency roles immediately:</p>
                    <div class="demo-buttons-row">
                        <button type="button" class="btn btn-outline demo-login-btn" data-email="agent@sema.borno.gov.ng">
                            <i class="fa-solid fa-user-shield"></i> SEMA Disaster Agent
                        </button>
                        <button type="button" class="btn btn-outline demo-login-btn" data-email="analyst@nimet.gov.ng">
                            <i class="fa-solid fa-chart-user"></i> Hydrologist / Analyst
                        </button>
                        <button type="button" class="btn btn-outline demo-login-btn" data-email="leader@borno.gov.ng">
                            <i class="fa-solid fa-users"></i> Community Leader
                        </button>
                    </div>
                </div>
            </section>
        </main>

        <footer class="landing-footer">
            <p>Borno State Regional Flood Forecasting System &bull; Powered by NiMet Telemetry & Machine Learning v1.0</p>
        </footer>
    </div>

    <!-- DASHBOARD WORKSPACE VIEW CONTAINER (With Sidebar & Workspaces) -->
    <div id="app-view-dashboard" class="app-layout" style="display: none;">
        <!-- Sidebar Navigation Component (Dashboard ONLY) -->
        <aside class="sidebar">
            <div class="brand">
                <div class="brand-icon"><i class="fa-solid fa-cloud-showers-water"></i></div>
                <div class="brand-text">
                    <h2>Borno FloodWatch</h2>
                    <span>Predictive Early Warning</span>
                </div>
            </div>

            <!-- Dashboard Sidebar Nav Menu (Landing Page item removed!) -->
            <nav class="nav-menu" id="main-nav-menu">
                <a href="#" class="nav-item active" data-page="page-overview">
                    <i class="fa-solid fa-house"></i> Overview Dashboard
                </a>
                <a href="#" class="nav-item" data-page="page-map">
                    <i class="fa-solid fa-map-location-dot"></i> GIS Regional Risk Map
                </a>
                <a href="#" class="nav-item" data-page="page-simulator">
                    <i class="fa-solid fa-sliders"></i> Scenario Simulator
                </a>
                <a href="#" class="nav-item" data-page="page-forecast">
                    <i class="fa-solid fa-calendar-week"></i> 7-Day Forecast
                </a>
                <a href="#" class="nav-item" data-page="page-trends">
                    <i class="fa-solid fa-chart-line"></i> Rainfall Trends
                </a>
                <a href="#" class="nav-item" data-page="page-past">
                    <i class="fa-solid fa-clock-rotate-left"></i> Past Telemetry Log
                </a>
                <a href="#" class="nav-item" data-page="page-analytics">
                    <i class="fa-solid fa-chart-pie"></i> Analytics & Insights
                </a>
                <a href="#" class="nav-item" data-page="page-history">
                    <i class="fa-solid fa-table-list"></i> Incident Log
                </a>
            </nav>

            <div class="sidebar-footer">
                <div class="agency-badge">
                    <i class="fa-solid fa-shield-halved"></i>
                    <div>
                        <strong>SEMA / NEMA</strong>
                        <small>Borno State Command</small>
                    </div>
                </div>
            </div>
        </aside>

        <!-- Main Workspace View Container -->
        <main class="main-content">
            <!-- Top App Bar -->
            <header class="top-bar">
                <div class="page-title-group">
                    <button type="button" class="btn btn-outline btn-sm" id="btn-nav-to-landing" title="Return to Standalone Landing Page">
                        <i class="fa-solid fa-house"></i> Home
                    </button>
                    <div class="page-title">
                        <h1 id="active-page-header-title">Overview Dashboard</h1>
                        <p class="subtitle">Case Study: Borno State, Nigeria &bull; Machine Learning Engine v1.0</p>
                    </div>
                </div>
                <div class="top-bar-actions">
                    <!-- User Profile & Auth Controls -->
                    <div id="user-profile-badge" class="user-auth-badge">
                        <button type="button" class="btn btn-primary" id="btn-open-auth-modal">
                            <i class="fa-solid fa-right-to-bracket"></i> Sign In / Register
                        </button>
                    </div>

                    <!-- Role-Based Persona Selector -->
                    <div class="persona-selector">
                        <label><i class="fa-solid fa-user-gear"></i> View Mode:</label>
                        <select id="persona-role-select" class="select-input">
                            <option value="agent" selected>Disaster Agent (SEMA/NEMA)</option>
                            <option value="leader">Community Leader</option>
                            <option value="analyst">Hydrologist / Analyst</option>
                        </select>
                    </div>

                    <button type="button" class="btn btn-outline" id="btn-help-modal" title="Help & System Documentation">
                        <i class="fa-solid fa-circle-question"></i> Help
                    </button>
                    <div class="live-indicator">
                        <span class="pulse-dot"></span>
                        <span id="current-date-display">Live Monitoring</span>
                    </div>
                </div>
            </header>
'''

    final_content = head_part + new_body + dashboard_pages + '\n        </main>\n    </div>\n\n' + tail_part

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(final_content)

    print("Successfully restructured static/index.html!")

if __name__ == '__main__':
    update_index_html()
