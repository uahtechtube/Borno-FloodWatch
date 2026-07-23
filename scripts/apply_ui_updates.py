import os
import re

def update_index_html():
    file_path = 'static/index.html'
    with open(file_path, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Remove Launch Dashboard button from Landing Header actions
    landing_header_old = '''            <div class="landing-header-actions">
                <div id="user-profile-badge-landing" class="user-auth-badge">
                    <button type="button" class="btn btn-outline btn-open-auth-modal-trigger" id="btn-landing-login-top">
                        <i class="fa-solid fa-right-to-bracket"></i> Sign In
                    </button>
                </div>
                <button type="button" class="btn btn-primary" id="btn-launch-dashboard-top">
                    <i class="fa-solid fa-gauge-high"></i> Launch Dashboard <i class="fa-solid fa-arrow-right"></i>
                </button>
            </div>'''

    landing_header_new = '''            <div class="landing-header-actions">
                <div id="user-profile-badge-landing" class="user-auth-badge">
                    <button type="button" class="btn btn-primary btn-open-auth-modal-trigger" id="btn-landing-login-top">
                        <i class="fa-solid fa-right-to-bracket"></i> Agency Sign In
                    </button>
                </div>
            </div>'''

    html = html.replace(landing_header_old, landing_header_new)

    # 2. Remove Launch Dashboard button from Landing Hero actions
    hero_actions_old = '''                    <div class="hero-actions">
                        <button type="button" class="btn btn-primary btn-lg" id="btn-launch-dashboard-hero">
                            <i class="fa-solid fa-gauge-high"></i> Enter Forecasting Dashboard
                        </button>
                        <button type="button" class="btn btn-outline btn-lg" id="btn-landing-login-hero">
                            <i class="fa-solid fa-user-lock"></i> Agency Sign In
                        </button>
                    </div>'''

    hero_actions_new = '''                    <div class="hero-actions">
                        <button type="button" class="btn btn-primary btn-lg btn-open-auth-modal-trigger" id="btn-landing-login-hero">
                            <i class="fa-solid fa-user-lock"></i> Agency Sign In / Access Portal
                        </button>
                    </div>'''

    html = html.replace(hero_actions_old, hero_actions_new)

    # 3. Remove Home button from Dashboard Top Bar
    title_group_old = '''                <div class="page-title-group">
                    <button type="button" class="btn btn-outline btn-sm" id="btn-nav-to-landing" title="Return to Standalone Landing Page">
                        <i class="fa-solid fa-house"></i> Home
                    </button>
                    <div class="page-title">
                        <h1 id="active-page-header-title">Overview Dashboard</h1>
                        <p class="subtitle">Case Study: Borno State, Nigeria &bull; Machine Learning Engine v1.0</p>
                    </div>
                </div>'''

    title_group_new = '''                <div class="page-title">
                    <h1 id="active-page-header-title">Overview Dashboard</h1>
                    <p class="subtitle">Case Study: Borno State, Nigeria &bull; Machine Learning Engine v1.0</p>
                </div>'''

    html = html.replace(title_group_old, title_group_new)

    # 4. Enhance Auth Modal markup structure in static/index.html
    modal_old = '''<!-- Authentication Modal (Login / Sign Up) -->
    <div class="modal-overlay" id="auth-modal">
        <div class="modal-card auth-modal-card">
            <div class="modal-header">
                <h3><i class="fa-solid fa-user-lock"></i> Borno FloodWatch Portal Sign In</h3>
                <button class="modal-close" id="btn-close-auth-modal">&times;</button>
            </div>
            <div class="modal-body">
                <!-- Auth Tab Switcher -->
                <div class="auth-tabs">
                    <button type="button" class="auth-tab-btn active" id="tab-btn-login">Sign In</button>
                    <button type="button" class="auth-tab-btn" id="tab-btn-register">Register Account</button>
                </div>

                <!-- Error / Status Alert Box -->
                <div id="auth-alert-msg" class="auth-alert" style="display:none;"></div>

                <!-- Login Form -->
                <form id="form-login" class="auth-form active">
                    <div class="form-group">
                        <label><i class="fa-solid fa-envelope"></i> Email Address</label>
                        <input type="email" id="login-email" class="input-field" placeholder="agent@sema.borno.gov.ng" required />
                    </div>
                    <div class="form-group">
                        <label><i class="fa-solid fa-lock"></i> Password</label>
                        <input type="password" id="login-password" class="input-field" placeholder="••••••••" required />
                    </div>
                    <button type="submit" class="btn btn-primary btn-block"><i class="fa-solid fa-right-to-bracket"></i> Sign In to Account</button>

                    <div class="auth-divider"><span>OR 1-CLICK DEMO LOGIN</span></div>
                    <div class="demo-quick-list">
                        <button type="button" class="btn btn-outline btn-sm demo-login-btn" data-email="agent@sema.borno.gov.ng"><i class="fa-solid fa-user-shield"></i> SEMA Agent Demo</button>
                        <button type="button" class="btn btn-outline btn-sm demo-login-btn" data-email="analyst@nimet.gov.ng"><i class="fa-solid fa-chart-user"></i> Analyst Demo</button>
                    </div>
                </form>

                <!-- Registration Form -->
                <form id="form-register" class="auth-form" style="display:none;">
                    <div class="form-group">
                        <label><i class="fa-solid fa-user"></i> Full Name</label>
                        <input type="text" id="reg-fullname" class="input-field" placeholder="e.g. Sani Abubakar" required />
                    </div>
                    <div class="form-group">
                        <label><i class="fa-solid fa-envelope"></i> Email Address</label>
                        <input type="email" id="reg-email" class="input-field" placeholder="sani@sema.borno.gov.ng" required />
                    </div>
                    <div class="form-group">
                        <label><i class="fa-solid fa-building"></i> Organization / Department</label>
                        <input type="text" id="reg-org" class="input-field" placeholder="SEMA Borno Command" />
                    </div>
                    <div class="form-row">
                        <div class="form-group">
                            <label><i class="fa-solid fa-user-gear"></i> Role Persona</label>
                            <select id="reg-role" class="select-input">
                                <option value="agent">Disaster Agent (SEMA/NEMA)</option>
                                <option value="analyst">Hydrologist / Analyst</option>
                                <option value="leader">Community Leader</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label><i class="fa-solid fa-lock"></i> Password</label>
                            <input type="password" id="reg-password" class="input-field" placeholder="Min. 6 characters" required />
                        </div>
                    </div>
                    <button type="submit" class="btn btn-primary btn-block"><i class="fa-solid fa-user-plus"></i> Create Agency Account</button>
                </form>
            </div>
        </div>
    </div>'''

    modal_new = '''<!-- Authentication Modal (Login / Sign Up) -->
    <div class="modal-overlay" id="auth-modal">
        <div class="modal-card auth-modal-card">
            <div class="auth-modal-glow"></div>
            <div class="modal-header auth-header-custom">
                <div class="auth-header-title-group">
                    <div class="auth-header-icon"><i class="fa-solid fa-shield-halved"></i></div>
                    <div>
                        <h3>Borno FloodWatch Portal</h3>
                        <p class="auth-subtitle">Secure Emergency Agency Sign In</p>
                    </div>
                </div>
                <button class="modal-close" id="btn-close-auth-modal">&times;</button>
            </div>
            <div class="modal-body auth-modal-body">
                <!-- Auth Tab Switcher -->
                <div class="auth-tabs">
                    <button type="button" class="auth-tab-btn active" id="tab-btn-login">
                        <i class="fa-solid fa-right-to-bracket"></i> Sign In
                    </button>
                    <button type="button" class="auth-tab-btn" id="tab-btn-register">
                        <i class="fa-solid fa-user-plus"></i> Register Account
                    </button>
                </div>

                <!-- Error / Status Alert Box -->
                <div id="auth-alert-msg" class="auth-alert" style="display:none;"></div>

                <!-- Login Form -->
                <form id="form-login" class="auth-form active">
                    <div class="form-group">
                        <label><i class="fa-solid fa-envelope"></i> Email Address</label>
                        <input type="email" id="login-email" class="input-field" placeholder="agent@sema.borno.gov.ng" required />
                    </div>
                    <div class="form-group">
                        <label><i class="fa-solid fa-lock"></i> Password</label>
                        <input type="password" id="login-password" class="input-field" placeholder="••••••••" required />
                    </div>
                    <button type="submit" class="btn btn-primary btn-block btn-auth-submit">
                        <span>Sign In to Account</span> <i class="fa-solid fa-arrow-right"></i>
                    </button>

                    <div class="auth-divider"><span>OR 1-CLICK DEMO PERSONA</span></div>
                    <div class="demo-quick-list">
                        <button type="button" class="btn btn-outline btn-sm demo-login-btn" data-email="agent@sema.borno.gov.ng">
                            <i class="fa-solid fa-user-shield"></i> SEMA Agent
                        </button>
                        <button type="button" class="btn btn-outline btn-sm demo-login-btn" data-email="analyst@nimet.gov.ng">
                            <i class="fa-solid fa-chart-user"></i> Hydrologist
                        </button>
                        <button type="button" class="btn btn-outline btn-sm demo-login-btn" data-email="leader@borno.gov.ng">
                            <i class="fa-solid fa-users"></i> Community Leader
                        </button>
                    </div>
                </form>

                <!-- Registration Form -->
                <form id="form-register" class="auth-form" style="display:none;">
                    <div class="form-group">
                        <label><i class="fa-solid fa-user"></i> Full Name</label>
                        <input type="text" id="reg-fullname" class="input-field" placeholder="e.g. Sani Abubakar" required />
                    </div>
                    <div class="form-group">
                        <label><i class="fa-solid fa-envelope"></i> Email Address</label>
                        <input type="email" id="reg-email" class="input-field" placeholder="sani@sema.borno.gov.ng" required />
                    </div>
                    <div class="form-group">
                        <label><i class="fa-solid fa-building"></i> Organization / Department</label>
                        <input type="text" id="reg-org" class="input-field" placeholder="SEMA Borno Command" />
                    </div>
                    <div class="form-row">
                        <div class="form-group">
                            <label><i class="fa-solid fa-user-gear"></i> Role Persona</label>
                            <select id="reg-role" class="select-input">
                                <option value="agent">Disaster Agent (SEMA/NEMA)</option>
                                <option value="analyst">Hydrologist / Analyst</option>
                                <option value="leader">Community Leader</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label><i class="fa-solid fa-lock"></i> Password</label>
                            <input type="password" id="reg-password" class="input-field" placeholder="Min. 6 characters" required />
                        </div>
                    </div>
                    <button type="submit" class="btn btn-primary btn-block btn-auth-submit">
                        <span>Create Agency Account</span> <i class="fa-solid fa-user-plus"></i>
                    </button>
                </form>
            </div>
        </div>
    </div>'''

    html = html.replace(modal_old, modal_new)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print("Updated static/index.html markup!")

if __name__ == '__main__':
    update_index_html()
