import os

def apply_mobile_sidebar_toggle():
    # 1. Update static/index.html
    file_html = 'static/index.html'
    with open(file_html, 'r', encoding='utf-8') as f:
        html = f.read()

    # Insert hamburger toggle button into top bar
    old_topbar = '''            <header class="top-bar">
                <div class="page-title">'''

    new_topbar = '''            <header class="top-bar">
                <button type="button" id="btn-mobile-sidebar-toggle" class="btn-mobile-menu" title="Toggle Navigation Drawer">
                    <i class="fa-solid fa-bars"></i>
                </button>
                <div class="page-title">'''

    html = html.replace(old_topbar, new_topbar)

    # Insert sidebar overlay backdrop
    old_dash_start = '<div id="app-view-dashboard" class="app-layout" style="display: none;">'
    new_dash_start = '<div id="app-view-dashboard" class="app-layout" style="display: none;">\n        <div id="sidebar-overlay" class="sidebar-backdrop"></div>'

    html = html.replace(old_dash_start, new_dash_start)

    with open(file_html, 'w', encoding='utf-8') as f:
        f.write(html)

    print("Updated static/index.html with mobile hamburger toggle and backdrop overlay.")

    # 2. Append CSS rules to static/css/style.css
    file_css = 'static/css/style.css'
    css_drawer = '''

/* Mobile Sidebar Drawer System */
.btn-mobile-menu {
    display: none;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    border-radius: 10px;
    background: rgba(30, 41, 59, 0.8);
    border: 1px solid var(--border-color);
    color: #0ea5e9;
    font-size: 1.25rem;
    cursor: pointer;
    transition: all 0.25s ease;
    flex-shrink: 0;
}

.btn-mobile-menu:hover {
    background: rgba(14, 165, 233, 0.2);
    border-color: #0ea5e9;
    color: #38bdf8;
}

.sidebar-backdrop {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    background: rgba(15, 23, 42, 0.75);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    z-index: 998;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.sidebar-backdrop.active {
    opacity: 1;
    pointer-events: auto;
}

@media (max-width: 1024px) {
    .btn-mobile-menu {
        display: flex;
    }

    .sidebar {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 280px !important;
        height: 100vh !important;
        z-index: 999 !important;
        background: rgba(15, 23, 42, 0.98) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(14, 165, 233, 0.3) !important;
        border-bottom: none !important;
        transform: translateX(-100%);
        transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 10px 0 30px rgba(0, 0, 0, 0.6);
        padding: 1.5rem 1.25rem !important;
        display: flex !important;
        flex-direction: column !important;
    }

    .sidebar.mobile-open {
        transform: translateX(0) !important;
    }

    .sidebar .nav-menu {
        display: flex !important;
        flex-direction: column !important;
        overflow-x: visible !important;
        overflow-y: auto !important;
        white-space: normal !important;
        flex: 1;
    }

    .sidebar .nav-item {
        width: 100%;
        margin-bottom: 0.4rem;
    }

    .sidebar .sidebar-footer {
        display: block !important;
        margin-top: auto;
    }
}
'''
    with open(file_css, 'a', encoding='utf-8') as f:
        f.write(css_drawer)

    print("Appended mobile drawer CSS rules to static/css/style.css.")

    # 3. Update static/js/dashboard.js with mobile drawer toggle JS logic
    file_js = 'static/js/dashboard.js'
    with open(file_js, 'r', encoding='utf-8') as f:
        js = f.read()

    js_drawer_code = '''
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
'''
    if 'setupMobileSidebarToggle' not in js:
        # Append inside initDashboard
        js = js.replace('setupEventListeners();', 'setupEventListeners();\n    setupMobileSidebarToggle();')
        js += '\n' + js_drawer_code

        with open(file_js, 'w', encoding='utf-8') as f:
            f.write(js)
        print("Updated static/js/dashboard.js with mobile menu drawer JS logic.")

if __name__ == '__main__':
    apply_mobile_sidebar_toggle()
