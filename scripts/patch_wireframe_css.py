#!/usr/bin/env python3
"""
Update styles.css with the exact Wireframe design system:
- Crisp white sidebar #FFFFFF, light border #E2E8F0
- Active sidebar items with subtle card border and shadow
- Clean topbar with breadcrumb & user avatar AK Amal Kettani
- Data Sources table matching Page 1
- Stepper panel matching Pages 2-5
- Universal white/gray palette matching all wireframe pages
"""

CSS_PATH = r"C:\projet_stockage_distibuer\frontend\src\styles.css"

with open(CSS_PATH, "r", encoding="utf-8") as f:
    old_css = f.read()

# Replace root variables
root_replacement = """:root {
  --bg-primary:        #FFFFFF;
  --bg-secondary:      #FAFAFA;
  --bg-tertiary:       #F1F5F9;

  /* Wireframe: White sidebar */
  --sidebar-bg:        #FFFFFF;
  --sidebar-border:    #E2E8F0;
  --sidebar-text:      #334155;
  --sidebar-hover:     #F8FAFC;
  --sidebar-active:    #FFFFFF;
  --sidebar-muted:     #64748B;

  --accent-primary:    #0F172A;
  --accent-hover:      #1E293B;
  --accent-light:      #334155;

  --text-primary:      #0F172A;
  --text-secondary:    #334155;
  --text-muted:        #64748B;
  --text-disabled:     #94A3B8;

  --border-default:    #E2E8F0;
  --border-subtle:     #F1F5F9;
  --border-strong:     #CBD5E1;

  --success:           #16A34A;
  --success-bg:        #F0FDF4;
  --warning:           #D97706;
  --warning-bg:        #FEF3C7;
  --danger:            #DC2626;
  --danger-bg:         #FEF2F2;
  --info:              #2563EB;
  --info-bg:           #EFF6FF;

  --shadow-sm:  0 1px 2px rgba(0, 0, 0, 0.04);
  --shadow-md:  0 4px 12px rgba(0, 0, 0, 0.06);

  --radius-sm:  6px;
  --radius-md:  8px;
  --radius-lg:  10px;

  --font-mono: 'SF Mono', Menlo, Consolas, Monaco, monospace;
}"""

import re
old_css = re.sub(r':root\s*\{[^}]+\}', root_replacement, old_css, count=1)

# Pixel-perfect wireframe styles appended at the very end
wireframe_css = """

/* ============================================================
   PIXEL-PERFECT WIREFRAME SPECIFICATION (Pages 1-7)
   ============================================================ */

/* ── App Layout ── */
.app-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: #FFFFFF;
}

/* ── Sidebar (Wireframe exact: #FFFFFF, 240px, border-right #E2E8F0) ── */
.sidebar {
  width: 240px;
  min-width: 240px;
  background: #FFFFFF;
  border-right: 1px solid #E2E8F0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100vh;
  overflow-y: auto;
  z-index: 10;
}

.sidebar-logo {
  padding: 24px 20px 20px 24px;
  display: flex;
  align-items: center;
  border-bottom: none;
}

.sidebar-brand-title {
  font-size: 15.5px;
  font-weight: 700;
  color: #0F172A;
  letter-spacing: -0.015em;
}

.sidebar-nav {
  padding: 0 14px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border-radius: 8px;
  border: 1px solid transparent;
  background: transparent;
  color: #334155;
  font-size: 13.5px;
  font-weight: 500;
  cursor: pointer;
  text-align: left;
  transition: all 0.15s;
  outline: none;
  width: 100%;
}
.nav-item:hover {
  background: #F8FAFC;
  color: #0F172A;
}
.nav-item.active {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  color: #0F172A;
  font-weight: 600;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}
.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: inherit;
}

.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid #F1F5F9;
}

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.sidebar-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #F1F5F9;
  color: #0F172A;
  font-weight: 700;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid #E2E8F0;
  flex-shrink: 0;
}

.sidebar-user-name {
  font-size: 13px;
  font-weight: 600;
  color: #0F172A;
}
.sidebar-user-role {
  font-size: 11px;
  color: #64748B;
}
.sidebar-logout {
  margin-left: auto;
  background: none;
  border: none;
  color: #94A3B8;
  cursor: pointer;
  font-size: 14px;
  padding: 4px;
  border-radius: 4px;
}
.sidebar-logout:hover { color: #0F172A; }

/* ── Topbar (Wireframe exact: #FFFFFF, 56px, border-bottom #E2E8F0) ── */
.topbar {
  background: #FFFFFF;
  border-bottom: 1px solid #E2E8F0;
  height: 56px;
  padding: 0 40px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  box-shadow: none;
}

.topbar-breadcrumb {
  font-size: 13.5px;
  font-weight: 600;
  color: #0F172A;
  display: flex;
  align-items: center;
  gap: 6px;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
  position: relative;
}

.topbar-user-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: background 0.15s;
}
.topbar-user-badge:hover { background: #F8FAFC; }

.topbar-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #F1F5F9;
  color: #0F172A;
  font-weight: 600;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid #E2E8F0;
}
.topbar-user-name {
  font-size: 13.5px;
  font-weight: 500;
  color: #0F172A;
}

.topbar-menu-dropdown {
  position: absolute;
  top: 44px;
  right: 0;
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 8px;
  box-shadow: 0 4px 14px rgba(0,0,0,0.08);
  padding: 6px;
  min-width: 160px;
  z-index: 100;
}
.topbar-menu-item {
  padding: 8px 12px;
  font-size: 13px;
  color: #DC2626;
  border-radius: 4px;
  cursor: pointer;
}
.topbar-menu-item:hover { background: #FEF2F2; }

/* ── Main Canvas & Page Area ── */
.page-area {
  flex: 1;
  overflow-y: auto;
  background: #FAFAFA;
  padding: 32px 48px;
}

/* ── Page 1: Data Sources Exact Wireframe ── */
.ds-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}
.ds-title {
  font-size: 28px;
  font-weight: 700;
  color: #0F172A;
  letter-spacing: -0.025em;
  line-height: 1.2;
  margin: 0;
}
.ds-subtitle {
  font-size: 14px;
  color: #475569;
  margin-top: 6px;
  margin-bottom: 0;
  line-height: 1.5;
}
.btn-add-source-main {
  background: #18181B;
  color: #FFFFFF;
  font-weight: 600;
  font-size: 13.5px;
  border-radius: 6px;
  padding: 9px 16px;
  border: 1px solid #18181B;
  cursor: pointer;
  transition: all 0.15s;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}
.btn-add-source-main:hover { background: #27272A; border-color: #27272A; }

.ds-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  gap: 16px;
}
.ds-search-box {
  position: relative;
  display: flex;
  align-items: center;
  width: 380px;
  max-width: 100%;
}
.ds-search-box svg {
  position: absolute;
  left: 12px;
  pointer-events: none;
}
.ds-search-input {
  width: 100%;
  border: 1px solid #CBD5E1;
  border-radius: 6px;
  padding: 9px 12px 9px 38px;
  font-size: 13.5px;
  background: #FFFFFF;
  color: #0F172A;
  outline: none;
  transition: border-color 0.15s;
}
.ds-search-input:focus { border-color: #0F172A; }

.ds-filter-pills {
  display: flex;
  align-items: center;
  gap: 8px;
}
.ds-pill {
  background: #FFFFFF;
  border: 1px solid #CBD5E1;
  color: #0F172A;
  font-weight: 500;
  font-size: 13px;
  padding: 7px 14px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.15s;
}
.ds-pill.active {
  background: #0F172A;
  border-color: #0F172A;
  color: #FFFFFF;
  font-weight: 600;
}
.ds-pill-num {
  font-size: 12px;
  opacity: 0.8;
  font-weight: 600;
}

/* ── Table (Page 1) ── */
.ds-table-wrapper {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 2px rgba(0,0,0,0.02);
}
.ds-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}
.ds-table th {
  background: #FAFAFA;
  border-bottom: 1px solid #E2E8F0;
  padding: 13px 18px;
  font-size: 12.5px;
  font-weight: 600;
  color: #64748B;
}
.ds-table td {
  padding: 16px 18px;
  border-bottom: 1px solid #F1F5F9;
  font-size: 13.5px;
  vertical-align: middle;
  color: #1E293B;
}
.ds-table tr:last-child td { border-bottom: none; }
.ds-table tr:hover { background: #F8FAFC; }

.ds-type-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #334155;
  font-size: 13.5px;
}
.ds-conn-name {
  font-weight: 600;
  color: #0F172A;
  font-size: 13.5px;
}
.ds-host-cell {
  font-family: var(--font-mono);
  font-size: 12.5px;
  color: #475569;
}
.ds-db-badge {
  font-family: var(--font-mono);
  font-size: 12px;
  color: #334155;
  background: #F1F5F9;
  padding: 3px 8px;
  border-radius: 4px;
  display: inline-block;
}

.ds-status-cell { display: flex; flex-direction: column; }
.ds-status-badge.status-connected {
  color: #16A34A;
  font-weight: 500;
  font-size: 13px;
  background: none;
  border: none;
  padding: 0;
}
.ds-status-badge.status-error {
  color: #DC2626;
  font-weight: 500;
  font-size: 13px;
  background: none;
  border: none;
  padding: 0;
}
.ds-status-badge.status-untested {
  color: #64748B;
  font-weight: 500;
  font-size: 13px;
  background: none;
  border: none;
  padding: 0;
}
.ds-status-sub {
  font-size: 11.5px;
  color: #DC2626;
  margin-top: 3px;
  max-width: 220px;
  line-height: 1.3;
}
.ds-last-test { font-size: 13px; color: #64748B; }

.ds-actions-group {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}
.ds-btn-action.ds-btn-test {
  border: 1px solid #CBD5E1;
  background: #FFFFFF;
  color: #0F172A;
  border-radius: 6px;
  padding: 6px 12px;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.ds-btn-action.ds-btn-test:hover { background: #F8FAFC; border-color: #94A3B8; }

.ds-btn-action.ds-btn-explore {
  border: 1px solid #0F172A;
  background: #FFFFFF;
  color: #0F172A;
  border-radius: 6px;
  padding: 6px 14px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
}
.ds-btn-action.ds-btn-explore:hover { background: #F8FAFC; }

.ds-btn-action.ds-btn-delete {
  border: none;
  background: transparent;
  color: #94A3B8;
  cursor: pointer;
  padding: 6px 8px;
  border-radius: 4px;
}
.ds-btn-action.ds-btn-delete:hover { color: #DC2626; background: #FEF2F2; }

.ds-table-footer {
  background: #FAFAFA;
  border-top: 1px solid #E2E8F0;
  padding: 13px 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12.5px;
  color: #64748B;
}

/* ── Pages 2-5: Ajouter une source (2-column layout) ── */
.add-source-view { max-width: 1280px; }
.add-source-header { margin-bottom: 24px; }
.add-source-title {
  font-size: 26px;
  font-weight: 700;
  color: #0F172A;
  letter-spacing: -0.02em;
  margin: 0;
}
.add-source-subtitle {
  font-size: 13.5px;
  color: #64748B;
  margin-top: 4px;
  line-height: 1.5;
}
.add-source-layout {
  display: grid;
  grid-template-columns: 1fr 360px;
  gap: 24px;
  align-items: flex-start;
}
.form-section-card {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 16px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.02);
}
.form-section-title {
  font-size: 15px;
  font-weight: 700;
  color: #0F172A;
  margin-bottom: 2px;
}
.form-section-desc {
  font-size: 12.5px;
  color: #64748B;
  margin-bottom: 16px;
}
.form-label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #1E293B;
  margin-bottom: 6px;
}
.form-input, .form-select {
  border: 1px solid #CBD5E1;
  border-radius: 6px;
  padding: 9px 12px;
  font-size: 13.5px;
  color: #0F172A;
  width: 100%;
  box-sizing: border-box;
  background: #FFFFFF;
  outline: none;
}
.form-input:focus, .form-select:focus {
  border-color: #0F172A;
}
.form-help {
  display: block;
  font-size: 11.5px;
  color: #64748B;
  margin-top: 4px;
}
.form-row-2 {
  display: flex;
  gap: 16px;
}
.form-row-2 > * { flex: 1; }

.form-footer-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 0;
  border-top: 1px solid #F1F5F9;
  margin-top: 8px;
}
.form-footer-buttons {
  display: flex;
  align-items: center;
  gap: 10px;
}

/* ── Test Stepper Panel (Pages 2-5) ── */
.test-panel-card {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 8px;
  padding: 22px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.02);
}
.test-panel-title {
  font-size: 15px;
  font-weight: 700;
  color: #0F172A;
  margin-bottom: 16px;
}

.test-idle-box {
  background: #F8FAFC;
  border: 1px dashed #CBD5E1;
  border-radius: 8px;
  padding: 20px 16px;
  text-align: center;
  margin-bottom: 16px;
}
.test-idle-icon { font-size: 24px; margin-bottom: 8px; }
.test-idle-heading { font-size: 14px; font-weight: 700; color: #0F172A; margin-bottom: 6px; }
.test-idle-text { font-size: 12.5px; color: #64748B; line-height: 1.5; margin: 0; }
.test-idle-info { font-size: 12px; color: #64748B; line-height: 1.5; }

.test-running-banner, .test-success-banner, .test-failed-banner {
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
}
.test-running-banner { background: #EFF6FF; border: 1px solid #BFDBFE; }
.test-success-banner { background: #F0FDF4; border: 1px solid #BBF7D0; }
.test-failed-banner  { background: #FEF2F2; border: 1px solid #FECACA; }

.success-banner-circle {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #16A34A;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
}
.failed-banner-circle {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #DC2626;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
}

.stepper-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.stepper-item {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid #F1F5F9;
}
.stepper-left { display: flex; align-items: flex-start; gap: 10px; flex: 1; }
.stepper-bullet {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
  margin-top: 2px;
}
.bullet-success { background: #F0FDF4; color: #16A34A; border: 1px solid #BBF7D0; }
.bullet-running { background: #EFF6FF; color: #2563EB; border: 1px solid #BFDBFE; }
.bullet-pending { background: #F8FAFC; color: #94A3B8; border: 1px solid #E2E8F0; }
.bullet-failed  { background: #FEF2F2; color: #DC2626; border: 1px solid #FECACA; }

.stepper-step-title { font-size: 13px; font-weight: 600; color: #0F172A; }
.stepper-step-detail { font-size: 11.5px; color: #64748B; margin-top: 2px; font-family: var(--font-mono); }
.stepper-step-error { font-size: 11.5px; color: #DC2626; margin-top: 2px; }

.badge-step-success { font-size: 12px; font-weight: 600; color: #16A34A; }
.badge-step-running { font-size: 12px; font-weight: 600; color: #2563EB; }
.badge-step-pending { font-size: 12px; font-weight: 500; color: #94A3B8; }
.badge-step-failed  { font-size: 12px; font-weight: 600; color: #DC2626; }

.metric-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 12.5px;
}
.metric-label { color: #64748B; }
.metric-value { font-weight: 600; color: #0F172A; }

.troubleshoot-box {
  background: #F8FAFC;
  border: 1px solid #E2E8F0;
  border-radius: 6px;
  padding: 12px;
  margin-top: 12px;
}
.troubleshoot-title { font-size: 12.5px; font-weight: 700; color: #0F172A; margin-bottom: 6px; }
.troubleshoot-list { margin: 0; padding-left: 18px; font-size: 12px; color: #334155; line-height: 1.5; }

.technical-details-box {
  background: #18181B;
  color: #E4E4E7;
  font-family: var(--font-mono);
  font-size: 11.5px;
  border-radius: 6px;
  padding: 10px 12px;
  margin-top: 10px;
  line-height: 1.4;
  word-break: break-all;
}

/* ── Empty States (Pages 6 & 7) ── */
.ds-empty-state {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 8px;
  padding: 60px 24px;
  text-align: center;
  margin-top: 24px;
}
.ds-empty-icon-circle {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: #F8FAFC;
  border: 1px solid #E2E8F0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}
.ds-empty-title {
  font-size: 17px;
  font-weight: 700;
  color: #0F172A;
  margin: 0 0 8px;
}
.ds-empty-desc {
  font-size: 13.5px;
  color: #64748B;
  max-width: 520px;
  margin: 0 auto 20px;
  line-height: 1.5;
}
"""

with open(CSS_PATH, "w", encoding="utf-8") as f:
    f.write(old_css + wireframe_css)

print("styles.css updated with wireframe styling.")
