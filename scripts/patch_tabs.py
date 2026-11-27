#!/usr/bin/env python3
"""
Patch app.component.html: replace all non-explorer tabs with unified design system.
Replaces by line ranges to avoid whitespace matching issues.
"""
import sys

HTML_FILE = r"C:\projet_stockage_distibuer\frontend\src\app\app.component.html"

# Read original
with open(HTML_FILE, "r", encoding="utf-8") as f:
    lines = f.readlines()

total = len(lines)
print(f"File has {total} lines")

# ── New OVERVIEW section (replaces lines 286..821, 0-indexed 285..820)
OVERVIEW_NEW = """      <!-- =========== VUE D'ENSEMBLE =========== -->
      <div *ngIf="activeTab==='overview'">

        <!-- PAGE HEADER -->
        <div class="ds-page-header">
          <div>
            <div class="ds-breadcrumb">WORKSPACE / PRODUCTION</div>
            <div class="ds-title" style="margin-top:4px;">Vue d'ensemble du cluster</div>
            <div class="ds-subtitle">Votre infrastructure, vos données. Une vision unifiée, en temps réel.</div>
          </div>
          <div style="display:flex;gap:10px;align-items:center;">
            <button class="ds-btn-secondary">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="margin-right:5px;vertical-align:middle;">
                <circle cx="12" cy="12" r="3"></circle>
                <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
              </svg>Paramètres
            </button>
            <button class="btn-add-source-main" (click)="setTab('ingestion')">+ Nouvelle ingestion</button>
          </div>
        </div>

        <!-- Status Banner -->
        <div class="ov-status-banner">
          <div style="display:flex;align-items:center;gap:10px;">
            <span class="status-dot-sm up"></span>
            <strong style="color:#0F172A;">7 services</strong>
            <span style="color:#1E293B;">— Tous opérationnels</span>
            <span style="color:#16A34A;font-weight:600;">✓</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;">
            <span class="ds-db-badge">HikariCP 10 conn.</span>
            <span class="ds-db-badge">Trino 444 :8080</span>
            <span class="ds-db-badge">Ceph S3 :8000</span>
            <span class="ds-db-badge">eu-west-1</span>
          </div>
        </div>

        <!-- KPI Cards -->
        <div class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-top-row">
              <span class="kpi-label">Services actifs</span>
              <div class="kpi-icon-box">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2">
                  <rect x="2" y="2" width="20" height="8" rx="2"></rect>
                  <rect x="2" y="14" width="20" height="8" rx="2"></rect>
                  <line x1="6" y1="6" x2="6.01" y2="6"></line>
                  <line x1="6" y1="18" x2="6.01" y2="18"></line>
                </svg>
              </div>
            </div>
            <div style="display:flex;align-items:baseline;gap:8px;">
              <div class="kpi-value">7 <span class="kpi-unit">/ 7</span></div>
              <span class="kpi-badge-ok">100%</span>
            </div>
            <div class="kpi-trend ok">✓ Tous les services sont en ligne</div>
          </div>

          <div class="kpi-card">
            <div class="kpi-top-row">
              <span class="kpi-label">Lignes dans le lakehouse</span>
              <div class="kpi-icon-box">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2">
                  <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
                  <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path>
                  <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
                </svg>
              </div>
            </div>
            <div class="kpi-value">335 719</div>
            <div class="kpi-trend ok">↗ +99 441 dernières 24h</div>
          </div>

          <div class="kpi-card">
            <div class="kpi-top-row">
              <span class="kpi-label">Stockage Ceph S3</span>
              <div class="kpi-icon-box">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2">
                  <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
                </svg>
              </div>
            </div>
            <div class="kpi-value">4.5 <span class="kpi-unit">GB</span></div>
            <div class="storage-mini-progress"><div class="storage-mini-fill" style="width:9%;"></div></div>
            <div style="font-size:11px;color:#64748B;margin-top:4px;">9% sur 50 GB disponibles</div>
          </div>

          <div class="kpi-card">
            <div class="kpi-top-row">
              <span class="kpi-label">Latence moyenne</span>
              <div class="kpi-icon-box">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2">
                  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                </svg>
              </div>
            </div>
            <div class="kpi-value">7 <span class="kpi-unit">ms</span></div>
            <div class="kpi-trend ok">↘ -12% vs. dernières 24h</div>
          </div>
        </div>

        <!-- Santé infrastructure -->
        <div class="form-section-card" style="margin-bottom:20px;">
          <div class="ov-section-hdr">
            <div>
              <div style="display:flex;align-items:center;gap:8px;">
                <span class="form-section-title">Santé de l'infrastructure</span>
                <span class="ds-db-badge">6</span>
              </div>
              <div class="ds-subtitle" style="margin-top:2px;">Supervision en temps réel de vos services connectés.</div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <span style="font-size:12px;color:#64748B;">• Actualisé il y a 22s</span>
              <button class="ds-btn-secondary" style="padding:7px 10px;" (click)="refreshHealth()">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="23 4 23 10 17 10"></polyline>
                  <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
                </svg>
              </button>
            </div>
          </div>

          <div class="services-grid">
            <!-- SQL Server -->
            <div class="ov-svc-card">
              <div class="ov-svc-top">
                <div style="display:flex;align-items:center;gap:10px;">
                  <div class="ov-svc-icon" style="background:#FEF2F2;color:#DC2626;">
                    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="2" width="20" height="8" rx="2"></rect><rect x="2" y="14" width="20" height="8" rx="2"></rect></svg>
                  </div>
                  <div>
                    <div class="ov-svc-name">Microsoft SQL Server <span class="ov-svc-ver">2022</span></div>
                    <div class="ov-svc-desc">Base de données relationnelle</div>
                  </div>
                </div>
                <span class="status-connected">● UP</span>
              </div>
              <div class="ov-svc-chips">
                <span class="ds-db-badge">:1433</span>
                <span class="ds-db-badge">app_db</span>
              </div>
              <div class="ov-svc-metric">
                <span style="font-weight:600;color:#1E293B;font-size:12.5px;">99 441 lignes</span>
                <span style="color:#16A34A;font-size:12px;">● ~8 ms</span>
              </div>
              <div class="sparkline-wrap">
                <svg width="100%" height="28" viewBox="0 0 240 28" preserveAspectRatio="none">
                  <defs><linearGradient id="sg-sql" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#16A34A" stop-opacity="0.15"/><stop offset="100%" stop-color="#16A34A" stop-opacity="0"/></linearGradient></defs>
                  <path d="M0 20 Q20 15,40 18 T80 13 T120 17 T160 11 T200 15 T240 13 L240 28 L0 28Z" fill="url(#sg-sql)"/>
                  <path d="M0 20 Q20 15,40 18 T80 13 T120 17 T160 11 T200 15 T240 13" fill="none" stroke="#16A34A" stroke-width="1.5"/>
                </svg>
              </div>
              <div class="ov-svc-footer">
                <span class="ov-stat-label">DISPONIBILITÉ</span>
                <span class="ov-stat-val">99.99%</span>
                <span class="ov-stat-period">— 24h</span>
              </div>
            </div>

            <!-- PostgreSQL -->
            <div class="ov-svc-card">
              <div class="ov-svc-top">
                <div style="display:flex;align-items:center;gap:10px;">
                  <div class="ov-svc-icon" style="background:#EFF6FF;color:#2563EB;">
                    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle></svg>
                  </div>
                  <div>
                    <div class="ov-svc-name">PostgreSQL <span class="ov-svc-ver">16</span></div>
                    <div class="ov-svc-desc">Base de données relationnelle</div>
                  </div>
                </div>
                <span class="status-connected">● UP</span>
              </div>
              <div class="ov-svc-chips">
                <span class="ds-db-badge">:5432</span>
                <span class="ds-db-badge">app_db</span>
              </div>
              <div class="ov-svc-metric">
                <span style="font-weight:600;color:#1E293B;font-size:12.5px;">450 Users</span>
                <span style="color:#16A34A;font-size:12px;">● ~5 ms</span>
              </div>
              <div class="sparkline-wrap">
                <svg width="100%" height="28" viewBox="0 0 240 28" preserveAspectRatio="none">
                  <defs><linearGradient id="sg-pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#16A34A" stop-opacity="0.15"/><stop offset="100%" stop-color="#16A34A" stop-opacity="0"/></linearGradient></defs>
                  <path d="M0 17 Q25 12,50 15 T100 19 T150 13 T200 15 T240 14 L240 28 L0 28Z" fill="url(#sg-pg)"/>
                  <path d="M0 17 Q25 12,50 15 T100 19 T150 13 T200 15 T240 14" fill="none" stroke="#16A34A" stroke-width="1.5"/>
                </svg>
              </div>
              <div class="ov-svc-footer">
                <span class="ov-stat-label">DISPONIBILITÉ</span>
                <span class="ov-stat-val">100%</span>
                <span class="ov-stat-period">— 24h</span>
              </div>
            </div>

            <!-- Trino -->
            <div class="ov-svc-card">
              <div class="ov-svc-top">
                <div style="display:flex;align-items:center;gap:10px;">
                  <div class="ov-svc-icon" style="background:#FDF4FF;color:#9333EA;">
                    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>
                  </div>
                  <div>
                    <div class="ov-svc-name">Trino <span class="ov-svc-ver">444</span></div>
                    <div class="ov-svc-desc">Moteur de requêtes fédérées</div>
                  </div>
                </div>
                <span class="status-connected">● UP</span>
              </div>
              <div class="ov-svc-chips">
                <span class="ds-db-badge">:8080</span>
                <span class="ds-db-badge">Persistent Metastore</span>
              </div>
              <div class="ov-svc-metric">
                <span style="font-weight:600;color:#1E293B;font-size:12.5px;">4 tables</span>
                <span style="color:#16A34A;font-size:12px;">● ~12 ms</span>
              </div>
              <div class="sparkline-wrap">
                <svg width="100%" height="28" viewBox="0 0 240 28" preserveAspectRatio="none">
                  <defs><linearGradient id="sg-trino" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#16A34A" stop-opacity="0.15"/><stop offset="100%" stop-color="#16A34A" stop-opacity="0"/></linearGradient></defs>
                  <path d="M0 19 Q30 11,60 17 T120 9 T180 15 T240 11 L240 28 L0 28Z" fill="url(#sg-trino)"/>
                  <path d="M0 19 Q30 11,60 17 T120 9 T180 15 T240 11" fill="none" stroke="#16A34A" stroke-width="1.5"/>
                </svg>
              </div>
              <div class="ov-svc-footer">
                <span class="ov-stat-label">DISPONIBILITÉ</span>
                <span class="ov-stat-val">100%</span>
                <span class="ov-stat-period">— 24h</span>
              </div>
            </div>

            <!-- Ceph S3 -->
            <div class="ov-svc-card">
              <div class="ov-svc-top">
                <div style="display:flex;align-items:center;gap:10px;">
                  <div class="ov-svc-icon" style="background:#FEF2F2;color:#EF4444;">
                    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path></svg>
                  </div>
                  <div>
                    <div class="ov-svc-name">Ceph S3 RADOS Gateway</div>
                    <div class="ov-svc-desc">Stockage objet distribué</div>
                  </div>
                </div>
                <span class="status-connected">● UP</span>
              </div>
              <div class="ov-svc-chips">
                <span class="ds-db-badge">:8000</span>
                <span class="ds-db-badge">storage-bucket</span>
              </div>
              <div class="ov-svc-metric">
                <span style="font-weight:600;color:#1E293B;font-size:12.5px;">4.5 GB utilisés</span>
                <span style="color:#16A34A;font-size:12px;">● ~9 ms</span>
              </div>
              <div class="sparkline-wrap">
                <svg width="100%" height="28" viewBox="0 0 240 28" preserveAspectRatio="none">
                  <defs><linearGradient id="sg-ceph" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#16A34A" stop-opacity="0.15"/><stop offset="100%" stop-color="#16A34A" stop-opacity="0"/></linearGradient></defs>
                  <path d="M0 21 Q30 15,60 19 T120 13 T180 17 T240 15 L240 28 L0 28Z" fill="url(#sg-ceph)"/>
                  <path d="M0 21 Q30 15,60 19 T120 13 T180 17 T240 15" fill="none" stroke="#16A34A" stroke-width="1.5"/>
                </svg>
              </div>
              <div class="ov-svc-footer">
                <span class="ov-stat-label">DISPONIBILITÉ</span>
                <span class="ov-stat-val">99.99%</span>
                <span class="ov-stat-period">— 24h</span>
              </div>
            </div>

            <!-- ETL Service -->
            <div class="ov-svc-card">
              <div class="ov-svc-top">
                <div style="display:flex;align-items:center;gap:10px;">
                  <div class="ov-svc-icon" style="background:#EEF2FF;color:#4F46E5;">
                    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="18" r="3"></circle><circle cx="6" cy="6" r="3"></circle><path d="M13 6h3a2 2 0 0 1 2 2v7"></path><line x1="6" y1="9" x2="6" y2="21"></line></svg>
                  </div>
                  <div>
                    <div class="ov-svc-name">Ingestion ETL Service</div>
                    <div class="ov-svc-desc">Pipeline de transformation</div>
                  </div>
                </div>
                <span class="status-connected">● UP</span>
              </div>
              <div class="ov-svc-chips">
                <span class="ds-db-badge">:5005</span>
                <span class="ds-db-badge">Docker Container</span>
              </div>
              <div class="ov-svc-metric">
                <span style="font-weight:600;color:#1E293B;font-size:12.5px;">Health OK</span>
                <span style="color:#16A34A;font-size:12px;">● ~2 ms</span>
              </div>
              <div class="sparkline-wrap">
                <svg width="100%" height="28" viewBox="0 0 240 28" preserveAspectRatio="none">
                  <defs><linearGradient id="sg-etl" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#16A34A" stop-opacity="0.15"/><stop offset="100%" stop-color="#16A34A" stop-opacity="0"/></linearGradient></defs>
                  <path d="M0 19 Q40 17,80 18 T160 17 T240 17 L240 28 L0 28Z" fill="url(#sg-etl)"/>
                  <path d="M0 19 Q40 17,80 18 T160 17 T240 17" fill="none" stroke="#16A34A" stroke-width="1.5"/>
                </svg>
              </div>
              <div class="ov-svc-footer">
                <span class="ov-stat-label">DISPONIBILITÉ</span>
                <span class="ov-stat-val">100%</span>
                <span class="ov-stat-period">— 24h</span>
              </div>
            </div>

            <!-- Spring Boot -->
            <div class="ov-svc-card">
              <div class="ov-svc-top">
                <div style="display:flex;align-items:center;gap:10px;">
                  <div class="ov-svc-icon" style="background:#F0FDF4;color:#16A34A;">
                    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path></svg>
                  </div>
                  <div>
                    <div class="ov-svc-name">Spring Boot Backend</div>
                    <div class="ov-svc-desc">API &amp; orchestration</div>
                  </div>
                </div>
                <span class="status-connected">● UP</span>
              </div>
              <div class="ov-svc-chips">
                <span class="ds-db-badge">:8081</span>
                <span class="ds-db-badge">HikariCP</span>
              </div>
              <div class="ov-svc-metric">
                <span style="font-weight:600;color:#1E293B;font-size:12.5px;">10 connexions pool</span>
                <span style="color:#16A34A;font-size:12px;">● ~6 ms</span>
              </div>
              <div class="sparkline-wrap">
                <svg width="100%" height="28" viewBox="0 0 240 28" preserveAspectRatio="none">
                  <defs><linearGradient id="sg-boot" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#16A34A" stop-opacity="0.15"/><stop offset="100%" stop-color="#16A34A" stop-opacity="0"/></linearGradient></defs>
                  <path d="M0 17 Q30 13,60 16 T120 15 T180 14 T240 15 L240 28 L0 28Z" fill="url(#sg-boot)"/>
                  <path d="M0 17 Q30 13,60 16 T120 15 T180 14 T240 15" fill="none" stroke="#16A34A" stroke-width="1.5"/>
                </svg>
              </div>
              <div class="ov-svc-footer">
                <span class="ov-stat-label">DISPONIBILITÉ</span>
                <span class="ov-stat-val">100%</span>
                <span class="ov-stat-period">— 24h</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Bottom split -->
        <div class="overview-bottom-grid">
          <!-- Activité récente -->
          <div class="form-section-card" style="padding:0;overflow:hidden;">
            <div class="ov-card-hdr">
              <div style="display:flex;align-items:center;gap:8px;">
                <span class="form-section-title" style="font-size:14px;">Activité récente</span>
                <span class="ds-db-badge">3</span>
              </div>
              <button class="ds-btn-ghost" (click)="setTab('audit')">Voir l'audit ➔</button>
            </div>
            <div class="ov-activity-list">
              <div class="ov-activity-row">
                <div class="ov-activity-dot success"></div>
                <div class="ov-activity-body">
                  <div style="display:flex;align-items:center;gap:6px;">
                    <span class="ov-activity-title">Ingestion terminée avec succès</span>
                    <span style="font-size:10px;font-weight:600;color:#16A34A;background:#F0FDF4;border:1px solid #BBF7D0;padding:1px 6px;border-radius:4px;">SUCCÈS</span>
                  </div>
                  <div class="ov-activity-sub">olist_orders ➔ Ceph S3 · 99 441 lignes · 28s</div>
                </div>
                <div class="ov-activity-time">il y a 1 min</div>
              </div>
              <div class="ov-activity-row">
                <div class="ov-activity-dot info"></div>
                <div class="ov-activity-body">
                  <div class="ov-activity-title">Metastore Trino synchronisé</div>
                  <div class="ov-activity-sub">4 tables disponibles dans ceph.datalake</div>
                </div>
                <div class="ov-activity-time">il y a 2 min</div>
              </div>
              <div class="ov-activity-row" style="border-bottom:none;">
                <div class="ov-activity-dot success"></div>
                <div class="ov-activity-body">
                  <div class="ov-activity-title">Connexion PostgreSQL établie</div>
                  <div class="ov-activity-sub">Pool HikariCP initialisé · 10 connexions actives</div>
                </div>
                <div class="ov-activity-time">il y a 12 min</div>
              </div>
            </div>
          </div>

          <!-- Stockage -->
          <div class="form-section-card" style="padding:20px;">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
              <span class="form-section-title" style="font-size:14px;">Répartition du stockage</span>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
              </svg>
            </div>
            <div style="display:flex;align-items:baseline;gap:8px;margin-bottom:14px;">
              <span style="font-size:28px;font-weight:700;color:#0F172A;letter-spacing:-0.02em;">4.5</span>
              <span style="font-size:14px;color:#64748B;font-weight:400;">GB</span>
              <span class="ds-db-badge" style="margin-left:4px;">Apache Parquet</span>
            </div>
            <div class="storage-multi-bar" style="margin-bottom:16px;">
              <div class="seg seg-1" style="width:40%;background:#0F172A;"></div>
              <div class="seg seg-2" style="width:25%;background:#334155;"></div>
              <div class="seg seg-3" style="width:20%;background:#64748B;"></div>
              <div class="seg seg-4" style="width:15%;background:#94A3B8;"></div>
            </div>
            <div style="display:flex;flex-direction:column;gap:9px;">
              <div class="ov-legend-row"><div style="display:flex;align-items:center;gap:7px;"><span style="width:10px;height:10px;border-radius:2px;background:#0F172A;display:inline-block;"></span><span style="font-size:12.5px;color:#1E293B;">olist_orders</span></div><span style="font-size:12.5px;font-weight:600;color:#0F172A;">1.8 GB</span></div>
              <div class="ov-legend-row"><div style="display:flex;align-items:center;gap:7px;"><span style="width:10px;height:10px;border-radius:2px;background:#334155;display:inline-block;"></span><span style="font-size:12.5px;color:#1E293B;">olist_order_payments</span></div><span style="font-size:12.5px;font-weight:600;color:#0F172A;">1.1 GB</span></div>
              <div class="ov-legend-row"><div style="display:flex;align-items:center;gap:7px;"><span style="width:10px;height:10px;border-radius:2px;background:#64748B;display:inline-block;"></span><span style="font-size:12.5px;color:#1E293B;">olist_customers</span></div><span style="font-size:12.5px;font-weight:600;color:#0F172A;">0.8 GB</span></div>
              <div class="ov-legend-row"><div style="display:flex;align-items:center;gap:7px;"><span style="width:10px;height:10px;border-radius:2px;background:#94A3B8;display:inline-block;"></span><span style="font-size:12.5px;color:#1E293B;">olist_products</span></div><span style="font-size:12.5px;font-weight:600;color:#0F172A;">0.6 GB</span></div>
            </div>
          </div>
        </div>

      </div>
"""

# ── New INGESTION section (replaces lines 1508..1648)
INGESTION_NEW = """      <!-- =========== PIPELINE ETL =========== -->
      <div *ngIf="activeTab==='ingestion'">
        <div class="ds-page-header">
          <div>
            <div class="ds-title">Pipeline ETL &amp; Ingestion Parquet</div>
            <div class="ds-subtitle">Extrayez les données SQL Server, transformez-les en Parquet et déversez-les dans Ceph S3.</div>
          </div>
        </div>

        <div class="row">
          <!-- Left: Config -->
          <div class="col-4">
            <div class="form-section-card">
              <div class="form-section-title" style="margin-bottom:16px;">⚙️ Configuration du job</div>
              <div class="form-section">
                <label class="form-label">Table source (SQL Server)</label>
                <select class="form-input" [(ngModel)]="ingestTable">
                  <option *ngFor="let t of availableTables" [value]="t">dbo.{{ t }}</option>
                </select>
              </div>

              <div class="form-section">
                <label class="form-label">Taille du lot (batch size)</label>
                <input type="number" class="form-input" [(ngModel)]="ingestBatchSize" min="1000" max="50000" step="1000">
                <div class="form-hint">{{ estimatedBatches }} batchs estimés pour cette table</div>
              </div>

              <div class="form-section">
                <label class="form-label">Colonne d'ordonnancement</label>
                <input type="text" class="form-input" [(ngModel)]="ingestOrderBy" placeholder="Détection automatique (clé primaire)">
              </div>

              <div class="form-section">
                <label class="form-label">Stratégie de partitionnement</label>
                <div class="partition-cards">
                  <div class="partition-card" [class.selected]="ingestPartitionBy==='order_status'" (click)="ingestPartitionBy='order_status'">
                    <div class="partition-card-title">🏷️ Hive Column</div>
                    <div class="partition-card-example">order_status=delivered/</div>
                  </div>
                  <div class="partition-card" [class.selected]="ingestPartitionBy==='ingest_date'" (click)="ingestPartitionBy='ingest_date'">
                    <div class="partition-card-title">📅 Par Date</div>
                    <div class="partition-card-example">ingest_date=2026-11/</div>
                  </div>
                  <div class="partition-card" [class.selected]="ingestPartitionBy==='none'" (click)="ingestPartitionBy='none'">
                    <div class="partition-card-title">📄 Direct</div>
                    <div class="partition-card-example">part_001.parquet</div>
                  </div>
                </div>
              </div>

              <div class="form-section">
                <label class="form-label">Bucket Ceph S3</label>
                <input type="text" class="form-input" [(ngModel)]="ingestBucket" placeholder="storage-bucket">
              </div>

              <div *ngIf="ingestionError" class="error-box">{{ ingestionError }}</div>
              <div *ngIf="ingestionResult" class="ingest-success-box">
                <div style="font-weight:600;color:#16A34A;margin-bottom:4px;">✓ Ingestion terminée avec succès</div>
                <div style="font-size:12px;color:#374151;">
                  {{ (ingestionResult.total_rows || 0).toLocaleString('fr-FR') }} lignes ·
                  {{ ingestionResult.duration_seconds?.toFixed(1) }}s ·
                  {{ ((ingestionResult.total_parquet_bytes || 0)/1048576).toFixed(1) }} Mo
                </div>
              </div>

              <button class="btn-add-source-main" style="width:100%;margin-top:4px;" (click)="startIngestion()" [disabled]="isIngesting">
                <span *ngIf="isIngesting" class="spinner"></span>
                {{ isIngesting ? 'Ingestion en cours…' : '▶ Démarrer l\'ingestion vers Ceph S3' }}
              </button>
            </div>
          </div>

          <!-- Right: Pipeline flow + History -->
          <div class="col-8">
            <div class="form-section-card" style="margin-bottom:16px;">
              <div class="form-section-title" style="margin-bottom:16px;">🔄 Flux du pipeline ETL</div>
              <div class="pipeline-flow">
                <div class="flow-node">
                  <div class="flow-icon-wrap">🟦</div>
                  <div class="flow-node-label">SQL Server<br><span style="font-size:9px;color:#64748B;">OLTP Source</span></div>
                </div>
                <div class="flow-arrow">→→</div>
                <div class="flow-node">
                  <div class="flow-icon-wrap">📄</div>
                  <div class="flow-node-label">Memory<br>Streaming</div>
                </div>
                <div class="flow-arrow">→→</div>
                <div class="flow-node">
                  <div class="flow-icon-wrap">🔧</div>
                  <div class="flow-node-label">PyArrow<br>Normalisation</div>
                </div>
                <div class="flow-arrow">→→</div>
                <div class="flow-node">
                  <div class="flow-icon-wrap">🗜️</div>
                  <div class="flow-node-label">Snappy<br>Compression</div>
                </div>
                <div class="flow-arrow">→→</div>
                <div class="flow-node">
                  <div class="flow-icon-wrap">🪣</div>
                  <div class="flow-node-label">Ceph S3<br>storage-bucket</div>
                </div>
                <div class="flow-arrow">→→</div>
                <div class="flow-node">
                  <div class="flow-icon-wrap">⚡</div>
                  <div class="flow-node-label">Trino<br>Metastore ✓</div>
                </div>
              </div>
            </div>

            <!-- History -->
            <div class="form-section-card" style="padding:0;overflow:hidden;">
              <div class="ov-card-hdr">
                <span class="form-section-title" style="font-size:14px;">📋 Historique des jobs</span>
                <button class="ds-btn-secondary" (click)="fetchIngestionHistory()">🔄 Actualiser</button>
              </div>
              <div style="padding:0;">
                <div class="loading-row" *ngIf="isLoadingHistory" style="padding:16px;"><div class="spinner"></div></div>
                <table class="ds-table" *ngIf="!isLoadingHistory && ingestionHistory.length > 0">
                  <thead><tr><th>Job ID</th><th>Table</th><th>Statut</th><th>Lignes</th><th>Durée</th><th></th></tr></thead>
                  <tbody>
                    <tr *ngFor="let job of ingestionHistory">
                      <td style="font-family:var(--font-mono);font-size:10px;color:#64748B;">{{ job.job_id | slice:0:24 }}…</td>
                      <td><span class="ds-db-badge">{{ job.table_name }}</span></td>
                      <td>
                        <span class="ds-status-badge" [class.status-connected]="job.status==='SUCCESS'" [class.status-error]="job.status==='ERROR'" [class.status-untested]="job.status==='RUNNING'">{{ job.status }}</span>
                      </td>
                      <td style="color:#1E293B;font-size:13px;">{{ (job.total_rows || 0).toLocaleString('fr-FR') }}</td>
                      <td style="color:#1E293B;font-size:13px;">{{ job.duration_seconds?.toFixed(1) }}s</td>
                      <td><button class="ds-btn-secondary" style="padding:5px 10px;font-size:12px;" *ngIf="job.transformations" (click)="openLineageDrawer(job)">🔍</button></td>
                    </tr>
                  </tbody>
                </table>
                <div class="ds-empty-state" *ngIf="!isLoadingHistory && ingestionHistory.length === 0">
                  <div style="font-size:28px;margin-bottom:8px;">📋</div><div>Aucun historique.</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
"""

# ── New S3 Browser section (replaces lines 1650..1710)
S3_NEW = """      <!-- =========== CEPH S3 BROWSER =========== -->
      <div *ngIf="activeTab==='s3browser'">
        <div class="ds-page-header">
          <div>
            <div class="ds-title">Ceph S3 Object Browser</div>
            <div class="ds-subtitle">Explorez les fichiers Parquet dans le bucket <span class="ds-db-badge">storage-bucket/datalake/</span></div>
          </div>
        </div>

        <div class="form-section-card" style="padding:0;overflow:hidden;">
          <div class="ov-card-hdr">
            <span class="form-section-title" style="font-size:14px;">📂 Fichiers dans le Data Lake</span>
            <button class="ds-btn-secondary" (click)="fetchS3Files()">🔄 Rafraîchir</button>
          </div>
          <div>
            <div class="loading-row" *ngIf="isLoadingS3Files" style="padding:16px;display:flex;align-items:center;gap:8px;"><div class="spinner"></div> Chargement…</div>
            <table class="ds-table" *ngIf="!isLoadingS3Files && s3Files.length > 0">
              <thead><tr><th>Chemin S3</th><th>Taille</th><th>Dernière modif.</th><th>Actions</th></tr></thead>
              <tbody>
                <tr *ngFor="let f of s3Files">
                  <td style="font-family:var(--font-mono);font-size:11.5px;color:#0F172A;">{{ f.key }}</td>
                  <td><span class="ds-db-badge">{{ f.size_bytes ? (f.size_bytes/1024).toFixed(0) + ' Ko' : '—' }}</span></td>
                  <td style="font-size:12px;color:#64748B;">{{ f.last_modified | slice:0:16 }}</td>
                  <td><button class="ds-btn-secondary" style="font-size:12px;padding:5px 12px;" (click)="previewParquet(f.key)">👁 Aperçu</button></td>
                </tr>
              </tbody>
            </table>
            <div class="ds-empty-state" *ngIf="!isLoadingS3Files && s3Files.length === 0">
              <div style="font-size:28px;margin-bottom:8px;">🪣</div><div>Aucun fichier trouvé dans le Data Lake.</div>
            </div>
          </div>
        </div>

        <!-- Parquet Preview -->
        <div class="form-section-card" style="margin-top:16px;padding:0;overflow:hidden;" *ngIf="selectedParquetPreview || isLoadingParquetPreview || parquetPreviewError">
          <div class="ov-card-hdr">
            <span class="form-section-title" style="font-size:14px;">📄 Aperçu Parquet</span>
            <button class="ds-btn-ghost" (click)="closeParquetPreview()">✕ Fermer</button>
          </div>
          <div style="padding:16px;">
            <div class="loading-row" *ngIf="isLoadingParquetPreview" style="display:flex;align-items:center;gap:8px;"><div class="spinner"></div> Lecture du fichier Parquet…</div>
            <div class="error-box" *ngIf="parquetPreviewError">{{ parquetPreviewError }}</div>
            <div *ngIf="selectedParquetPreview">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
                <span class="ds-db-badge">{{ selectedParquetPreview.total_rows }} lignes</span>
                <span class="ds-db-badge">{{ selectedParquetPreview.columns?.length }} colonnes</span>
                <span class="ds-db-badge" style="background:#F0FDF4;border-color:#BBF7D0;color:#16A34A;">Apache Parquet</span>
              </div>
              <div class="data-table-scroll">
                <table class="ds-table" *ngIf="selectedParquetPreview.preview?.length > 0">
                  <thead><tr><th *ngFor="let col of selectedParquetPreview.columns">{{ col }}</th></tr></thead>
                  <tbody>
                    <tr *ngFor="let row of selectedParquetPreview.preview">
                      <td *ngFor="let col of selectedParquetPreview.columns">
                        <span class="null-pill" *ngIf="row[col] === null">NULL</span>
                        <span *ngIf="row[col] !== null">{{ row[col] }}</span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
"""

# ── New CONSOLE section (replaces lines 1712..1760)
CONSOLE_NEW = """      <!-- =========== CONSOLE SQL FÉDÉRÉE =========== -->
      <div *ngIf="activeTab==='console'">
        <div class="ds-page-header">
          <div>
            <div class="ds-title">Console SQL Fédérée</div>
            <div class="ds-subtitle">Exécutez des requêtes SQL multi-sources via le moteur Trino (PostgreSQL, SQL Server, Ceph S3 Parquet).</div>
          </div>
        </div>

        <div class="form-section-card" style="padding:0;overflow:hidden;">
          <div class="ov-card-hdr">
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="form-section-title" style="font-size:14px;">💬 Requête Trino — Multi-sources</span>
              <span class="ds-db-badge" style="background:#EEF2FF;border-color:#C7D2FE;color:#4F46E5;">⚡ Trino 444</span>
            </div>
            <div style="display:flex;gap:8px;">
              <button class="ds-btn-secondary" style="font-size:12px;" (click)="loadCephParquetQueryConsole()">📦 Exemple Parquet S3</button>
              <button class="ds-btn-secondary" style="font-size:12px;" (click)="loadCrossQueryConsole()">🔗 Exemple Fédéré</button>
              <button class="btn-add-source-main" style="font-size:12px;padding:8px 16px;" (click)="executeCustomQuery()" [disabled]="isLoadingQuery">
                <span *ngIf="isLoadingQuery" class="spinner"></span> ▶ Exécuter
              </button>
            </div>
          </div>
          <div style="padding:16px;">
            <textarea class="sql-editor" [(ngModel)]="customQuery" rows="8" style="margin-bottom:12px;"></textarea>
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:14px;">
              <span class="ds-db-badge">ceph</span>
              <span class="ds-db-badge">postgres</span>
              <span class="ds-db-badge">sqlserver</span>
            </div>
            <div *ngIf="queryError" class="error-box">{{ queryError }}</div>
            <div *ngIf="queryResults.length > 0 && !queryError">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
                <span class="form-section-title" style="font-size:13.5px;">Résultats</span>
                <div style="display:flex;align-items:center;gap:8px;">
                  <span class="ds-db-badge">{{ queryResults.length }} lignes</span>
                  <span class="ds-db-badge" style="background:#EEF2FF;border-color:#C7D2FE;color:#4F46E5;">⚡ {{ queryExecutionTime }}ms · Trino Federated</span>
                </div>
              </div>
              <div class="data-table-scroll">
                <table class="ds-table">
                  <thead><tr><th *ngFor="let col of queryColumns">{{ col }}</th></tr></thead>
                  <tbody>
                    <tr *ngFor="let row of queryResults">
                      <td *ngFor="let col of queryColumns">
                        <span class="null-pill" *ngIf="row[col] === null || row[col] === undefined">NULL</span>
                        <span *ngIf="row[col] !== null && row[col] !== undefined">{{ row[col] }}</span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
"""

# ── New AUDIT section (replaces lines 1762..1796)
AUDIT_NEW = """      <!-- =========== AUDIT & LINÉAGE =========== -->
      <div *ngIf="activeTab==='audit'">
        <div class="ds-page-header">
          <div>
            <div class="ds-title">Audit &amp; Linéage des Données</div>
            <div class="ds-subtitle">Historique complet des jobs d'ingestion et matrice de transformation des colonnes.</div>
          </div>
          <button class="ds-btn-secondary" (click)="fetchIngestionHistory()">🔄 Actualiser</button>
        </div>

        <div class="form-section-card" style="padding:0;overflow:hidden;">
          <div class="ov-card-hdr">
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="form-section-title" style="font-size:14px;">📋 Tous les jobs d'ingestion</span>
            </div>
          </div>
          <div>
            <div class="loading-row" *ngIf="isLoadingHistory" style="padding:16px;"><div class="spinner"></div></div>
            <table class="ds-table" *ngIf="!isLoadingHistory && ingestionHistory.length > 0">
              <thead>
                <tr>
                  <th>Job ID</th><th>Table</th><th>Statut</th><th>Lignes</th>
                  <th>Parquet (Mo)</th><th>Durée (s)</th><th>Partition</th><th>Début</th><th>Linéage</th>
                </tr>
              </thead>
              <tbody>
                <tr *ngFor="let job of ingestionHistory">
                  <td style="font-family:var(--font-mono);font-size:10px;color:#64748B;">{{ job.job_id }}</td>
                  <td><span class="ds-db-badge">{{ job.table_name }}</span></td>
                  <td>
                    <span class="ds-status-badge" [class.status-connected]="job.status==='SUCCESS'" [class.status-error]="job.status==='ERROR'" [class.status-untested]="job.status==='RUNNING'">
                      {{ job.status === 'SUCCESS' ? '✓ Succès' : job.status === 'ERROR' ? '✗ Erreur' : '⏳ ' + job.status }}
                    </span>
                  </td>
                  <td style="font-size:13px;color:#1E293B;font-weight:500;">{{ (job.total_rows||0).toLocaleString('fr-FR') }}</td>
                  <td style="font-size:13px;color:#1E293B;">{{ job.total_parquet_bytes ? (job.total_parquet_bytes/1048576).toFixed(1) : '—' }}</td>
                  <td style="font-size:13px;color:#1E293B;">{{ job.duration_seconds?.toFixed(1) || '—' }}</td>
                  <td><span class="ds-db-badge" *ngIf="job.partition_by">{{ job.partition_by }}</span></td>
                  <td style="font-size:11px;color:#64748B;">{{ job.start_time | slice:0:16 }}</td>
                  <td><button class="ds-btn-secondary" style="font-size:12px;padding:5px 10px;" *ngIf="job.transformations" (click)="openLineageDrawer(job)">🔍 Inspecter</button></td>
                </tr>
              </tbody>
            </table>
            <div class="ds-empty-state" *ngIf="!isLoadingHistory && ingestionHistory.length === 0">
              <div style="font-size:28px;margin-bottom:8px;">🔍</div><div>Aucun historique disponible.</div>
            </div>
          </div>
        </div>
      </div>
"""

# ── Now reassemble the file by line ranges
# Original line ranges (1-indexed):
#   Overview:   286..821  (0-indexed: 285..820)  -> new OVERVIEW_NEW
#   Ingestion: 1508..1648 (0-indexed: 1507..1647) -> new INGESTION_NEW
#   S3:        1650..1710 (0-indexed: 1649..1709) -> new S3_NEW
#   Console:   1712..1760 (0-indexed: 1711..1759) -> new CONSOLE_NEW
#   Audit:     1762..1796 (0-indexed: 1761..1795) -> new AUDIT_NEW

segments = [
    (0, 285, None),              # before overview
    (285, 821, OVERVIEW_NEW),    # overview replaced
    (821, 1507, None),           # explorer section (keep)
    (1507, 1648, INGESTION_NEW), # ingestion replaced
    (1648, 1650, None),          # blank lines
    (1650, 1710, S3_NEW),        # s3browser replaced
    (1710, 1712, None),          # blank lines
    (1712, 1760, CONSOLE_NEW),   # console replaced
    (1760, 1762, None),          # blank lines
    (1762, 1796, AUDIT_NEW),     # audit replaced
    (1796, total, None),         # rest (drawer, closing tags)
]

out_parts = []
for (start, end, replacement) in segments:
    if replacement is not None:
        out_parts.append(replacement)
    else:
        out_parts.append("".join(lines[start:end]))

result = "".join(out_parts)

# Write patched file
with open(HTML_FILE, "w", encoding="utf-8") as f:
    f.write(result)

new_lines = result.count("\n")
print(f"Done — wrote {new_lines} lines to {HTML_FILE}")
