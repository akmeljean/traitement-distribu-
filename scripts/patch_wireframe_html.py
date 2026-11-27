#!/usr/bin/env python3
"""
Pixel-perfect refactor of app.component.html to match Data_Platform_—_Wireframe.pdf:
1. Pure white sidebar with Data Platform logo and clean active item cards.
2. Wireframe topbar with breadcrumbs on left and AK Amal Kettani v on right.
3. Clean Data Sources view (Page 1) without duplicated subnav bar.
4. Clean Source Explorer view.
"""
import re

HTML_PATH = r"C:\projet_stockage_distibuer\frontend\src\app\app.component.html"

with open(HTML_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Replace the Sidebar & Topbar block from <!-- SIDEBAR --> to <!-- PAGE AREA -->
old_sidebar_re = re.compile(
    r'<!-- SIDEBAR -->.*?<!-- PAGE AREA -->',
    re.DOTALL
)

new_sidebar_topbar = """<!-- SIDEBAR (PIXEL-PERFECT WIREFRAME) -->
  <nav class="sidebar">
    <div class="sidebar-logo">
      <div style="display:flex;align-items:center;gap:10px;">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
          <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="#0F172A"/>
          <path d="M2 12L12 17L22 12" stroke="#0F172A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M2 17L12 22L22 17" stroke="#0F172A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span class="sidebar-brand-title">Data Platform</span>
      </div>
    </div>

    <div class="sidebar-nav">
      <!-- 1. Data Sources -->
      <button class="nav-item" [class.active]="activeTab==='explorer' && explorerSubTab!=='tables'" (click)="setTab('explorer'); explorerSubTab='sources'">
        <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
          <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path>
          <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
        </svg>
        <span>Data Sources</span>
      </button>

      <!-- 2. Source Explorer -->
      <button class="nav-item" [class.active]="activeTab==='explorer' && explorerSubTab==='tables'" (click)="setTab('explorer'); explorerSubTab='tables'">
        <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <line x1="8" y1="6" x2="21" y2="6"></line>
          <line x1="8" y1="12" x2="21" y2="12"></line>
          <line x1="8" y1="18" x2="21" y2="18"></line>
          <line x1="3" y1="6" x2="3.01" y2="6"></line>
          <line x1="3" y1="12" x2="3.01" y2="12"></line>
          <line x1="3" y1="18" x2="3.01" y2="18"></line>
        </svg>
        <span>Source Explorer</span>
      </button>

      <!-- 3. Storage -->
      <button class="nav-item" [class.active]="activeTab==='s3browser'" (click)="setTab('s3browser')">
        <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
          <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
          <line x1="12" y1="22.08" x2="12" y2="12"></line>
        </svg>
        <span>Storage</span>
      </button>

      <!-- 4. Storage Jobs -->
      <button class="nav-item" [class.active]="activeTab==='ingestion' || activeTab==='audit'" (click)="setTab('ingestion')">
        <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
        </svg>
        <span>Storage Jobs</span>
      </button>

      <div style="height: 1px; background: #F1F5F9; margin: 12px 4px;"></div>

      <!-- 5. Console SQL -->
      <button class="nav-item" [class.active]="activeTab==='console'" (click)="setTab('console')">
        <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <polyline points="4 17 10 11 4 5"></polyline>
          <line x1="12" y1="19" x2="20" y2="19"></line>
        </svg>
        <span>Console SQL</span>
      </button>

      <!-- 6. Vue d'ensemble -->
      <button class="nav-item" [class.active]="activeTab==='overview'" (click)="setTab('overview')">
        <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <rect x="3" y="3" width="7" height="7"></rect>
          <rect x="14" y="3" width="7" height="7"></rect>
          <rect x="14" y="14" width="7" height="7"></rect>
          <rect x="3" y="14" width="7" height="7"></rect>
        </svg>
        <span>Vue d'ensemble</span>
      </button>
    </div>

    <!-- Sidebar Footer -->
    <div class="sidebar-footer">
      <div class="sidebar-user" (click)="toggleUserMenu()">
        <div class="sidebar-avatar">AK</div>
        <div class="sidebar-user-info">
          <div class="sidebar-user-name">Amal Kettani</div>
          <div class="sidebar-user-role">Platform Lead</div>
        </div>
        <button class="sidebar-logout" (click)="logout(); $event.stopPropagation()" title="Déconnexion">↪</button>
      </div>
    </div>
  </nav>

  <!-- MAIN -->
  <div class="main-content">

    <!-- TOPBAR (PIXEL-PERFECT WIREFRAME) -->
    <div class="topbar">
      <div class="topbar-breadcrumb">
        <ng-container *ngIf="activeTab==='explorer'">
          <span *ngIf="explorerSubTab==='sources'">Data Sources</span>
          <span *ngIf="explorerSubTab==='add'">
            <span class="crumb-link" (click)="closeAddSource()" style="cursor:pointer; color:#64748B;">Data Sources</span>
            <span style="margin: 0 8px; color:#94A3B8;">›</span>
            <span style="color:#0F172A; font-weight:600;">Ajouter une connexion {{ newSource.type }}</span>
          </span>
          <span *ngIf="explorerSubTab==='tables'">
            <span class="crumb-link" (click)="explorerSubTab='sources'" style="cursor:pointer; color:#64748B;">Data Sources</span>
            <span style="margin: 0 8px; color:#94A3B8;">›</span>
            <span style="color:#0F172A; font-weight:600;">Source Explorer</span>
          </span>
        </ng-container>
        <ng-container *ngIf="activeTab==='s3browser'">Storage</ng-container>
        <ng-container *ngIf="activeTab==='ingestion'">Storage Jobs</ng-container>
        <ng-container *ngIf="activeTab==='console'">Console SQL</ng-container>
        <ng-container *ngIf="activeTab==='overview'">Vue d'ensemble</ng-container>
        <ng-container *ngIf="activeTab==='audit'">
          <span class="crumb-link" (click)="setTab('ingestion')" style="cursor:pointer; color:#64748B;">Storage Jobs</span>
          <span style="margin: 0 8px; color:#94A3B8;">›</span>
          <span style="color:#0F172A; font-weight:600;">Audit &amp; Linéage</span>
        </ng-container>
      </div>

      <div class="topbar-right">
        <div class="topbar-user-badge" (click)="toggleUserMenu()">
          <div class="topbar-avatar">AK</div>
          <span class="topbar-user-name">Amal Kettani</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#64748B" stroke-width="2.2">
            <path d="M6 9l6 6 6-6"></path>
          </svg>
        </div>
        <div class="topbar-menu-dropdown" *ngIf="showUserMenu">
          <div class="topbar-menu-item" (click)="logout()">↪ Se déconnecter</div>
        </div>
      </div>
    </div>

    <!-- PAGE AREA -->"""

content, count = old_sidebar_re.subn(new_sidebar_topbar, content, count=1)
print(f"Sidebar/Topbar replaced: {count}")

# 2. In explorer tab, remove the inner subnav bar if present
subnav_re = re.compile(
    r'<!-- Barre de sous-navigation Explorateur / Sources -->\s*<div class="explorer-subnav-bar">.*?</div>\s*</div>',
    re.DOTALL
)
content, sub_count = subnav_re.subn('', content, count=1)
print(f"Explorer subnav removed: {sub_count}")

# 3. Write back
with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Updated app.component.html successfully.")
