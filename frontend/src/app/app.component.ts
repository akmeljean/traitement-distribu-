import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { AuthModalComponent } from './components/auth-modal/auth-modal.component';

interface HealthStatus {
  [key: string]: { status?: string; message?: string; error?: string; service?: string; endpoint?: string; };
}
interface UserProfile { id: number; name: string; email: string; country: string; created_at: string; token?: string; }

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, AuthModalComponent],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent implements OnInit {
  title = 'NexusData Lakehouse';

  // Auth
  currentUser: UserProfile | null = null;
  authMode: 'login' | 'register' = 'login';
  loginForm = { email: '', password: '' };
  registerForm = { name: '', email: '', password: '', country: 'France' };
  showPassword = false;
  rememberMe = true;
  isLoadingAuth = false;
  authError = '';
  authSuccess = '';
  demoAccounts: any[] = [];
  showDemoAccounts = false;

  // Cluster
  clusterStatus: HealthStatus = {};
  isLoadingStatus = false;

  // Navigation (default to 'explorer' / 'sources' matching wireframe)
  activeTab: string = 'explorer';

  // User menu dropdown
  showUserMenu: boolean = false;
  toggleUserMenu() { this.showUserMenu = !this.showUserMenu; }
  getUserInitials(): string {
    if (!this.currentUser?.name) return 'AK';
    const parts = this.currentUser.name.trim().split(/\s+/);
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return parts[0].slice(0, 2).toUpperCase();
  }

  // Explorer
  explorerSubTab: 'sources' | 'add' | 'tables' = 'sources';
  sourcesList: any[] = [];
  sourceSearch: string = '';
  sourceFilter: 'all' | 'connected' | 'error' | 'untested' | 'disconnected' = 'all';
  isLoadingSources = false;

  newSource: any = {
    type: 'SQL Server',
    name: 'erp-production',
    host: 'sqlserver',
    port: 1433,
    database: 'app_db',
    authMethod: 'Authentification SQL Server',
    username: 'sa',
    password: '',
    encrypt: true,
    trustServerCertificate: true,
    timeout: 30
  };
  showSourcePassword = false;
  showAdvanced = false;

  testState: 'idle' | 'running' | 'success' | 'failed' = 'idle';
  testResult: any = null;
  testSteps: any[] = [];
  testElapsedSec = 0;
  testTimer: any = null;
  testCurrentStepNum = 1;

  // Modal d'authentification pour base déconnectée
  showAuthModal: boolean = false;
  authModalSource: any = null;
  authModalAction: 'test' | 'explore' | 'ingest' = 'test';
  pendingSwitchSgbd: string | null = null;
  connectedSgbds: { [sgbdId: string]: boolean } = {};
  authModalForm = {
    username: '',
    password: '',
    showPassword: false,
    error: '',
    isSubmitting: false
  };

  selectedSgbd = 'sqlserver';
  databaseList: any[] = [];
  selectedDatabase = 'app_db';
  currentSchema = 'dbo';
  sqlServerTables: any[] = [];
  selectedTable = '';
  selectedTableSchema: any[] = [];
  selectedColumns: { [col: string]: boolean } = {};
  selectAllColumns = true;
  sqlServerLimit = 50;
  sqlServerOffset = 0;
  sqlServerTotalRows = 0;
  sqlServerMode: 'visual' | 'sql' = 'visual';
  isLoadingDatabases = false;
  isLoadingTables = false;
  isLoadingSchema = false;
  isLoadingQuery = false;
  queryResults: any[] = [];
  queryColumns: string[] = [];
  queryError = '';
  queryExecutionTime = 0;
  sqlServerDirectQuery = 'SELECT TOP 50 * FROM dbo.olist_orders ORDER BY order_id DESC;';
  customQuery = `SELECT \n    o.order_status,\n    count(*) AS nb_commandes,\n    round(sum(p.payment_value), 2) AS total_ca\nFROM ceph.datalake.olist_orders o\nJOIN ceph.datalake.olist_order_payments p ON o.order_id = p.order_id\nGROUP BY o.order_status\nORDER BY total_ca DESC`;

  // Ingestion
  ingestSgbd = 'sqlserver';
  ingestDatabase = 'app_db';
  ingestSchema = 'dbo';
  isLoadingIngestTables = false;
  currentPartitionColumn = 'order_status';

  ingestSgbdList = [
    { id: 'sqlserver', name: 'Microsoft SQL Server', icon: '🟦', database: 'app_db', schema: 'dbo', defaultTable: 'olist_orders', defaultPartition: 'order_status' },
    { id: 'postgres', name: 'PostgreSQL', icon: '🐘', database: 'app_db', schema: 'public', defaultTable: 'users', defaultPartition: 'country' },
    { id: 'mariadb', name: 'MariaDB', icon: '🐬', database: 'app_db', schema: 'app_db', defaultTable: 'mariadb_products', defaultPartition: 'category' }
  ];

  ingestTableOptions: Array<{ name: string; schema: string; rowCount?: number }> = [
    { name: 'olist_orders', schema: 'dbo', rowCount: 99441 },
    { name: 'olist_order_payments', schema: 'dbo', rowCount: 103886 },
    { name: 'olist_customers', schema: 'dbo', rowCount: 99441 },
    { name: 'olist_products', schema: 'dbo', rowCount: 32951 },
    { name: 'olist_order_items', schema: 'dbo', rowCount: 112650 },
    { name: 'olist_sellers', schema: 'dbo', rowCount: 3095 }
  ];

  availableTables = ['olist_orders', 'olist_order_payments', 'olist_customers', 'olist_products', 'olist_order_items', 'olist_sellers'];
  ingestTable = 'olist_orders';
  ingestBatchSize = 10000;
  ingestBucket = 'storage-bucket';
  ingestPrefix = 'datalake/';
  ingestOrderBy = '';
  ingestPartitionBy = 'order_status';
  isIngesting = false;
  ingestionResult: any = null;
  ingestionError = '';
  ingestionHistory: any[] = [];
  isLoadingHistory = false;

  // S3 Browser
  s3Files: any[] = [];
  s3Prefix: string = 'datalake/';
  s3Bucket: string = 'storage-bucket';
  isLoadingS3Files = false;
  selectedParquetPreview: any = null;
  isLoadingParquetPreview = false;
  parquetPreviewError = '';

  // Lineage Drawer
  showLineageDrawer = false;
  lineageJob: any = null;

  constructor(private http: HttpClient) { }

  ngOnInit(): void {
    const saved = localStorage.getItem('app_user') || sessionStorage.getItem('app_user');
    const token = localStorage.getItem('app_token') || sessionStorage.getItem('app_token');
    if (saved && token) {
      try { this.currentUser = JSON.parse(saved); } catch { localStorage.removeItem('app_user'); }
    } else {
      this.currentUser = null;
      localStorage.removeItem('app_user');
      sessionStorage.removeItem('app_user');
    }
    this.refreshHealth();
    this.loadDemoAccounts();
    if (this.currentUser) {
      this.fetchIngestionHistory();
      this.fetchSources();
    }
  }

  // ===== Auth =====
  togglePassword() { this.showPassword = !this.showPassword; }
  toggleDemoAccounts() { this.showDemoAccounts = !this.showDemoAccounts; }

  forgotPassword() {
    this.authError = '';
    this.authSuccess = "Veuillez contacter votre administrateur de cluster (admin@cluster.local) pour réinitialiser vos identifiants.";
  }

  contactAdmin() {
    this.authError = '';
    this.authSuccess = "Demande d'accès transmise au pôle Platform Engineering. Vous recevrez une invitation par email.";
  }

  loginWithGoogle() {
    this.authError = '';
    this.authSuccess = "Connexion Google Workspace SSO (domaine entreprise)...";
    if (this.demoAccounts && this.demoAccounts.length > 0) {
      setTimeout(() => {
        this.useDemoAccount(this.demoAccounts[0]);
        this.submitLogin();
      }, 400);
    }
  }

  submitLogin() {
    if (!this.loginForm.email || !this.loginForm.password) { this.authError = 'Email et mot de passe requis.'; return; }
    this.isLoadingAuth = true; this.authError = ''; this.authSuccess = '';
    this.http.post<{ message: string; user: UserProfile; accessToken?: string; refreshToken?: string }>('/api/auth/login', this.loginForm).subscribe({
      next: (res) => {
        this.currentUser = res.user;
        const storage = this.rememberMe ? localStorage : sessionStorage;
        storage.setItem('app_user', JSON.stringify(res.user));
        const token = res.accessToken || (res.user as any)?.accessToken || (res.user as any)?.token;
        const refreshToken = res.refreshToken || (res.user as any)?.refreshToken;
        if (token) {
          localStorage.setItem('app_token', token);
          sessionStorage.setItem('app_token', token);
        }
        if (refreshToken) {
          localStorage.setItem('app_refresh_token', refreshToken);
          sessionStorage.setItem('app_refresh_token', refreshToken);
        }
        this.authSuccess = 'Connexion validée via PostgreSQL & JWT émis !';
        this.isLoadingAuth = false;
        this.fetchIngestionHistory();
        this.fetchSources();
      },
      error: (err) => { this.isLoadingAuth = false; this.authError = err.error?.error || 'Identifiants incorrects.'; }
    });
  }

  submitRegister() {
    if (!this.registerForm.name || !this.registerForm.email || !this.registerForm.password) { this.authError = 'Tous les champs sont requis.'; return; }
    this.isLoadingAuth = true; this.authError = ''; this.authSuccess = '';
    this.http.post<{ message: string; user: UserProfile; accessToken?: string; refreshToken?: string }>('/api/auth/register', this.registerForm).subscribe({
      next: (res) => {
        this.currentUser = res.user;
        localStorage.setItem('app_user', JSON.stringify(res.user));
        const token = res.accessToken || (res.user as any)?.accessToken || (res.user as any)?.token;
        const refreshToken = res.refreshToken || (res.user as any)?.refreshToken;
        if (token) {
          localStorage.setItem('app_token', token);
          sessionStorage.setItem('app_token', token);
        }
        if (refreshToken) {
          localStorage.setItem('app_refresh_token', refreshToken);
          sessionStorage.setItem('app_refresh_token', refreshToken);
        }
        this.authSuccess = 'Compte créé dans PostgreSQL & JWT émis !';
        this.isLoadingAuth = false;
        this.fetchIngestionHistory();
      },
      error: (err) => { this.isLoadingAuth = false; this.authError = err.error?.error || "Erreur d'inscription."; }
    });
  }

  logout() {
    this.http.post('/api/auth/logout', {}).subscribe({ error: () => { } });
    this.currentUser = null;
    localStorage.removeItem('app_user');
    localStorage.removeItem('app_token');
    localStorage.removeItem('app_refresh_token');
    sessionStorage.clear();
    this.authError = ''; this.authSuccess = ''; this.loginForm.password = '';
  }

  loadDemoAccounts() {
    this.http.get<any[]>('/api/auth/demo-accounts').subscribe({ next: d => this.demoAccounts = d, error: () => { } });
  }

  useDemoAccount(acc: any) {
    this.authMode = 'login'; this.loginForm.email = acc.email; this.loginForm.password = acc.sample_password;
    this.authError = ''; this.authSuccess = ''; this.showDemoAccounts = false;
  }

  // ===== Navigation =====
  setTab(tab: string) {
    this.activeTab = tab;
    this.queryError = '';
    if (tab === 'overview') { this.refreshHealth(); this.fetchIngestionHistory(); }
    if (tab === 'explorer') {
      this.fetchSources();
      if (this.databaseList.length === 0 && !this.isSgbdDisconnected(this.selectedSgbd)) {
        this.selectSgbd(this.selectedSgbd);
      }
    }
    if (tab === 'ingestion') { this.fetchIngestionHistory(); this.loadIngestTables(this.ingestSgbd, false); }
    if (tab === 's3browser') { this.fetchS3Files(); }
    if (tab === 'audit') { this.fetchIngestionHistory(); }
    if (tab === 'console') { /* ready */ }
  }

  getTabLabel(): string {
    const labels: any = {
      overview: "Vue d'ensemble",
      explorer: this.explorerSubTab === 'tables' ? 'Source Explorer' : (this.explorerSubTab === 'add' ? `Ajouter une connexion ${this.newSource?.type || ''}` : 'Data Sources'),
      ingestion: 'Storage Jobs',
      s3browser: 'Storage',
      console: 'Console SQL',
      audit: 'Audit & Linéage'
    };
    return labels[this.activeTab] || this.activeTab;
  }

  // ===== Cluster Health =====
  refreshHealth() {
    this.isLoadingStatus = true;
    this.http.get<HealthStatus>('/api/status').subscribe({
      next: s => { this.clusterStatus = s; this.isLoadingStatus = false; },
      error: () => { this.clusterStatus = { backend: { status: 'DOWN' } }; this.isLoadingStatus = false; }
    });
  }

  getServiceStatus(key: string): string { return this.clusterStatus[key]?.status || '…'; }
  getServiceMessage(key: string): string { return this.clusterStatus[key]?.message || this.clusterStatus[key]?.error || ''; }

  countServicesUp(): number {
    return Object.values(this.clusterStatus).filter(s => s?.status === 'UP').length;
  }

  getTopKpis(): string[] {
    const up = this.countServicesUp();
    return [`${up}/7 Services UP`, `Trino 444 · :8080`, `HikariCP Pool: 10`, `Ceph S3 · :8000`];
  }

  // ===== Data Sources & Add Connection =====
  fetchSources() {
    this.isLoadingSources = true;
    this.http.get<any[]>('/api/explorer/sources').subscribe({
      next: (res) => {
        this.sourcesList = res;
        this.isLoadingSources = false;
        ['sqlserver', 'postgres', 'mariadb', 'trino'].forEach(sgbd => {
          const isConn = res.some(s => (s.sgbd || '').toLowerCase().trim() === sgbd && s.status === 'CONNECTED');
          this.connectedSgbds[sgbd] = isConn;
        });
      },
      error: () => {
        this.isLoadingSources = false;
      }
    });
  }

  filteredSources(): any[] {
    return this.sourcesList.filter(s => {
      // Status filter
      if (this.sourceFilter === 'connected' && s.status !== 'CONNECTED') return false;
      if (this.sourceFilter === 'error' && s.status !== 'ERROR') return false;
      if (this.sourceFilter === 'untested' && s.status !== 'UNTESTED') return false;
      if (this.sourceFilter === 'disconnected' && s.status !== 'DISCONNECTED') return false;

      // Text search
      if (!this.sourceSearch.trim()) return true;
      const q = this.sourceSearch.toLowerCase().trim();
      return (s.name && s.name.toLowerCase().includes(q)) ||
        (s.host && s.host.toLowerCase().includes(q)) ||
        (s.database && s.database.toLowerCase().includes(q)) ||
        (s.type && s.type.toLowerCase().includes(q));
    });
  }

  countSources(status: string): number {
    if (status === 'all') return this.sourcesList.length;
    if (status === 'connected') return this.sourcesList.filter(s => s.status === 'CONNECTED').length;
    if (status === 'error') return this.sourcesList.filter(s => s.status === 'ERROR').length;
    if (status === 'untested') return this.sourcesList.filter(s => s.status === 'UNTESTED').length;
    if (status === 'disconnected') return this.sourcesList.filter(s => s.status === 'DISCONNECTED').length;
    return 0;
  }

  openAddSource(defaultType: string = 'SQL Server') {
    this.newSource = {
      type: defaultType,
      name: defaultType.toLowerCase().includes('sql') ? 'erp-production' : (defaultType.toLowerCase().includes('post') ? 'postgres-app' : 'lakehouse-core'),
      host: defaultType.toLowerCase().includes('sql') ? 'sqlserver' : (defaultType.toLowerCase().includes('post') ? 'postgres' : 'trino'),
      port: defaultType.toLowerCase().includes('sql') ? 1433 : (defaultType.toLowerCase().includes('post') ? 5432 : 8080),
      database: 'app_db',
      authMethod: 'Authentification SQL Server',
      username: defaultType.toLowerCase().includes('sql') ? 'sa' : (defaultType.toLowerCase().includes('post') ? 'postgres' : 'admin'),
      password: '',
      encrypt: true,
      trustServerCertificate: true,
      timeout: 30
    };
    this.onSourceTypeChange();
    this.testState = 'idle';
    this.testResult = null;
    this.testSteps = [];
    this.showSourcePassword = false;
    this.showAdvanced = false;
    this.explorerSubTab = 'add';
  }

  closeAddSource() {
    this.cancelSourceTest();
    this.explorerSubTab = 'sources';
  }

  onSourceTypeChange() {
    const t = this.newSource.type.toLowerCase();
    const defaultHosts = ['sqlserver', 'postgres', 'mariadb', 'trino', 'localhost'];
    const isDefaultHost = !this.newSource.host || defaultHosts.includes(this.newSource.host.toLowerCase());
    if (t.includes('sql server')) {
      if (isDefaultHost) this.newSource.host = 'sqlserver';
      this.newSource.port = 1433;
      this.newSource.authMethod = 'Authentification SQL Server';
      this.newSource.username = 'sa';
      this.newSource.password = 'YourStrong@Passw0rd';
    } else if (t.includes('postgres')) {
      if (isDefaultHost) this.newSource.host = 'postgres';
      this.newSource.port = 5432;
      this.newSource.authMethod = 'Identifiants PostgreSQL';
      this.newSource.username = 'postgres';
      this.newSource.password = 'postgres_password';
    } else if (t.includes('maria')) {
      if (isDefaultHost) this.newSource.host = 'mariadb';
      this.newSource.port = 3306;
      this.newSource.authMethod = 'Identifiants MariaDB';
      this.newSource.username = 'root';
      this.newSource.password = 'mariadb_password';
    } else if (t.includes('iceberg')) {
      if (isDefaultHost) this.newSource.host = 'trino';
      this.newSource.port = 8181;
      this.newSource.authMethod = 'REST Token / Anonyme';
      this.newSource.database = 'iceberg';
      this.newSource.username = 'admin';
      this.newSource.password = '';
    } else if (t.includes('trino')) {
      if (isDefaultHost) this.newSource.host = 'trino';
      this.newSource.port = 8080;
      this.newSource.authMethod = 'Authentification Trino';
      this.newSource.username = 'admin';
      this.newSource.password = '';
    }
  }

  runSourceTest(sourceToTest?: any) {
    const src = sourceToTest || this.newSource;
    this.testState = 'running';
    this.testResult = null;
    this.testElapsedSec = 0;
    this.testCurrentStepNum = 1;

    // Simulation visuelle réactive du stepper pendant la requête réseau
    const step1Detail = `${src.host}:${src.port}`;
    const step3Detail = `En tant que ${src.username || 'anonyme'}`;
    const step4Detail = src.database || 'app_db';

    this.testSteps = [
      { step: 1, title: 'Joindre le serveur', detail: step1Detail, status: 'RUNNING', statusText: 'En cours…' },
      { step: 2, title: 'Sécuriser la connexion', detail: 'Chiffrée (TLS)', status: 'PENDING', statusText: 'En attente' },
      { step: 3, title: "S'authentifier", detail: step3Detail, status: 'PENDING', statusText: 'En attente' },
      { step: 4, title: 'Ouvrir la base de données', detail: step4Detail, status: 'PENDING', statusText: 'En attente' }
    ];

    clearInterval(this.testTimer);
    this.testTimer = setInterval(() => {
      this.testElapsedSec++;
      if (this.testElapsedSec === 1) {
        this.testCurrentStepNum = 2;
        if (this.testSteps[0].status === 'RUNNING') {
          this.testSteps[0].status = 'SUCCESS';
          this.testSteps[0].statusText = 'Réussi';
          this.testSteps[1].status = 'RUNNING';
          this.testSteps[1].statusText = 'En cours…';
        }
      } else if (this.testElapsedSec === 2) {
        this.testCurrentStepNum = 3;
        if (this.testSteps[1].status === 'RUNNING') {
          this.testSteps[1].status = 'SUCCESS';
          this.testSteps[1].statusText = 'Réussi';
          this.testSteps[2].status = 'RUNNING';
          this.testSteps[2].statusText = 'En cours…';
        }
      } else if (this.testElapsedSec === 3) {
        this.testCurrentStepNum = 4;
        if (this.testSteps[2].status === 'RUNNING') {
          this.testSteps[2].status = 'SUCCESS';
          this.testSteps[2].statusText = 'Réussi';
          this.testSteps[3].status = 'RUNNING';
          this.testSteps[3].statusText = 'En cours…';
        }
      }
    }, 1000);

    this.http.post<any>('/api/explorer/sources/test', src).subscribe({
      next: (res) => {
        clearInterval(this.testTimer);
        this.testResult = res;
        this.testSteps = res.steps || this.testSteps;
        this.testState = res.success ? 'success' : 'failed';

        // Si testé depuis la liste des sources, mettre à jour la carte dans le tableau
        if (sourceToTest) {
          sourceToTest.status = res.success ? 'CONNECTED' : 'ERROR';
          sourceToTest.statusLabel = res.success ? 'Connectée' : 'Échec';
          sourceToTest.statusDesc = res.message;
          sourceToTest.lastTest = 'À l\'instant';
          if (res.serverVersion) sourceToTest.serverVersion = res.serverVersion;
          if (res.responseTimeMs) sourceToTest.responseTimeMs = res.responseTimeMs;
        }
      },
      error: (err) => {
        clearInterval(this.testTimer);
        this.testState = 'failed';
        this.testResult = {
          success: false,
          title: 'Erreur technique de test',
          message: err.error?.error || err.message,
          technicalDetails: err.message,
          suggestions: ['Vérifiez les paramètres de connexion.', 'Assurez-vous que le service est joignable.']
        };
      }
    });
  }

  cancelSourceTest() {
    clearInterval(this.testTimer);
    if (this.testState === 'running') {
      this.testState = 'idle';
      this.testResult = null;
      this.testSteps = [];
    }
  }

  saveSource() {
    if (!this.newSource.name || !this.newSource.host) return;
    const toSave = {
      ...this.newSource,
      status: this.testState === 'success' ? 'CONNECTED' : (this.testState === 'failed' ? 'ERROR' : 'UNTESTED'),
      statusLabel: this.testState === 'success' ? 'Connectée' : (this.testState === 'failed' ? 'Échec' : 'Non testée'),
      statusDesc: this.testResult?.message || (this.testState === 'success' ? 'Connecté avec succès' : 'Connexion enregistrée'),
      lastTest: this.testState === 'success' ? 'À l\'instant' : (this.testState === 'failed' ? 'Échoué à l\'instant' : 'Jamais'),
      serverVersion: this.testResult?.serverVersion || this.newSource.type,
      responseTimeMs: this.testResult?.responseTimeMs || 30
    };

    this.http.post<any>('/api/explorer/sources', toSave).subscribe({
      next: () => {
        this.fetchSources();
        this.explorerSubTab = 'sources';
      },
      error: (err) => {
        alert("Erreur lors de l'enregistrement de la source : " + (err.error?.error || err.message));
      }
    });
  }

  deleteSource(id: string, event?: Event) {
    if (event) event.stopPropagation();
    if (!confirm('Voulez-vous vraiment supprimer cette source de données ?')) return;
    this.http.delete<any>(`/api/explorer/sources/${id}`).subscribe({
      next: () => this.fetchSources()
    });
  }

  disconnectSource(source: any, event?: Event) {
    if (event) event.stopPropagation();
    this.http.post<any>(`/api/explorer/sources/${source.id}/disconnect`, {}).subscribe({
      next: (res) => {
        source.status = 'DISCONNECTED';
        source.statusLabel = 'Déconnectée';
        source.statusDesc = res.message || 'Connexion fermée par l\'utilisateur';
        source.lastTest = 'Déconnectée à l\'instant';
        source.responseTimeMs = null;
        const sgbdId = (source.sgbd || '').toLowerCase().trim();
        const hasOtherConnected = this.sourcesList.some(s => (s.sgbd || '').toLowerCase().trim() === sgbdId && s.id !== source.id && s.status === 'CONNECTED');
        if (!hasOtherConnected) {
          this.connectedSgbds[sgbdId] = false;
        }
      },
      error: (err) => {
        alert('Erreur lors de la déconnexion : ' + (err.error?.message || err.error?.error || err.message));
      }
    });
  }

  disconnectAllSources() {
    if (!confirm('Voulez-vous vraiment fermer toutes les connexions actives aux bases de données ?')) return;
    this.http.post<any>('/api/explorer/sources/disconnect-all', {}).subscribe({
      next: () => {
        this.fetchSources();
      },
      error: (err) => {
        alert('Erreur : ' + (err.error?.error || err.message));
      }
    });
  }

  getSgbdSource(sgbdId: string): any {
    const idClean = (sgbdId || '').toLowerCase();
    const match = this.sourcesList.find(s => {
      const sSgbd = (s.sgbd || '').toLowerCase();
      const sType = (s.type || '').toLowerCase();
      return sSgbd === idClean || sType.includes(idClean);
    });
    if (match) return match;

    if (idClean === 'postgres') {
      return { id: 'src-postgres-core', name: 'postgres-core', type: 'PostgreSQL', sgbd: 'postgres', host: 'postgres', port: 5432, database: 'app_db', username: 'postgres', status: 'DISCONNECTED' };
    }
    if (idClean === 'mariadb') {
      return { id: 'src-mariadb-core', name: 'mariadb-core', type: 'MariaDB', sgbd: 'mariadb', host: 'mariadb', port: 3306, database: 'app_db', username: 'root', status: 'DISCONNECTED' };
    }
    if (idClean === 'trino') {
      return { id: 'src-iceberg-lake', name: 'iceberg-lakehouse', type: 'Apache Iceberg', sgbd: 'trino', host: 'trino', port: 8080, database: 'iceberg', username: 'admin', status: 'DISCONNECTED' };
    }
    return { id: 'src-erp-prod', name: 'erp-production', type: 'SQL Server', sgbd: 'sqlserver', host: 'sqlserver', port: 1433, database: 'app_db', username: 'sa', status: 'DISCONNECTED' };
  }

  isSgbdDisconnected(sgbdId: string): boolean {
    return !this.isSgbdConnected(sgbdId);
  }

  isSgbdConnected(sgbdId: string): boolean {
    const idClean = (sgbdId || '').toLowerCase().trim();
    if (this.connectedSgbds[idClean] === true) return true;
    if (this.connectedSgbds[idClean] === false) return false;
    const sources = this.sourcesList.filter(s => {
      const sSgbd = (s.sgbd || '').toLowerCase().trim();
      const sType = (s.type || '').toLowerCase().trim();
      return sSgbd === idClean || sType.includes(idClean);
    });
    if (sources.length > 0) {
      return sources.some(s => s.status === 'CONNECTED');
    }
    const src = this.getSgbdSource(sgbdId);
    return src ? src.status === 'CONNECTED' : false;
  }

  connectIngestSgbd() {
    const src = this.getSgbdSource(this.ingestSgbd);
    this.openAuthModal(src, 'ingest');
  }

  getSgbdDisplayName(sgbdId: string): string {
    if (sgbdId === 'sqlserver') return 'Microsoft SQL Server 2022';
    if (sgbdId === 'postgres') return 'PostgreSQL 16';
    if (sgbdId === 'mariadb') return 'MariaDB 11';
    if (sgbdId === 'trino') return 'Trino 444 (Ceph S3 & Iceberg)';
    return sgbdId;
  }

  onSelectSgbdClick(targetSgbd: string) {
    if (targetSgbd === this.selectedSgbd && !this.isSgbdDisconnected(targetSgbd) && this.sqlServerTables.length > 0) {
      return;
    }
    const src = this.getSgbdSource(targetSgbd);
    this.pendingSwitchSgbd = targetSgbd;
    this.openAuthModal(src, 'explore');
  }

  disconnectCurrentSgbd() {
    const sgbdId = this.selectedSgbd;
    this.connectedSgbds[sgbdId.toLowerCase().trim()] = false;
    const match = this.getSgbdSource(sgbdId);
    if (match) {
      this.disconnectSource(match);
      match.status = 'DISCONNECTED';
      match.statusLabel = 'Déconnectée';
      match.statusDesc = 'Connexion fermée par l\'utilisateur';
      match.lastTest = 'Déconnectée à l\'instant';
    } else {
      this.http.post<any>(`/api/explorer/sources/src-${sgbdId}/disconnect`, {}).subscribe({
        next: () => this.fetchSources(),
        error: () => { }
      });
    }
    this.databaseList = [];
    this.sqlServerTables = [];
    this.selectedTable = '';
    this.selectedTableSchema = [];
    this.queryResults = [];
    this.queryColumns = [];
    this.explorerSubTab = 'tables';
  }

  onTestClick(s: any) {
    if (s.status === 'DISCONNECTED') {
      this.openAuthModal(s, 'test');
    } else {
      this.runSourceTest(s);
    }
  }

  onExploreClick(s: any) {
    if (s.status === 'DISCONNECTED') {
      this.openAuthModal(s, 'explore');
    } else {
      this.exploreSource(s);
    }
  }

  openAuthModal(source: any, action: 'test' | 'explore' | 'ingest') {
    this.authModalSource = source;
    this.authModalAction = action;
    const t = (source.type || source.sgbd || '').toLowerCase();
    let defaultUser = source.username || '';
    let defaultPass = '';
    if (t.includes('maria')) {
      defaultUser = defaultUser || 'root';
      defaultPass = 'mariadb_password';
    } else if (t.includes('postgres')) {
      defaultUser = defaultUser || 'postgres';
      defaultPass = 'postgres_password';
    } else if (t.includes('sql server') || t.includes('sqlserver')) {
      defaultUser = defaultUser || 'sa';
      defaultPass = 'YourStrong@Passw0rd';
    } else {
      defaultUser = defaultUser || 'admin';
    }
    this.authModalForm = {
      username: defaultUser,
      password: defaultPass,
      showPassword: false,
      error: '',
      isSubmitting: false
    };
    this.showAuthModal = true;
  }

  closeAuthModal() {
    this.showAuthModal = false;
    this.authModalSource = null;
    this.pendingSwitchSgbd = null;
    this.authModalForm.isSubmitting = false;
    this.authModalForm.error = '';
  }

  getAuthUsernamePlaceholder(): string {
    const t = (this.authModalSource?.type || this.authModalSource?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'ex: root ou maria_user';
    if (t.includes('postgres')) return 'ex: postgres';
    if (t.includes('sql server') || t.includes('sqlserver')) return 'ex: sa';
    return 'ex: admin';
  }

  getAuthUsernameHelp(): string {
    const t = (this.authModalSource?.type || this.authModalSource?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'Compte MariaDB ayant les droits sur la base.';
    if (t.includes('postgres')) return 'Rôle PostgreSQL autorisé sur app_db.';
    if (t.includes('sql server') || t.includes('sqlserver')) return 'Administrateur système SQL Server (sa) ou compte SQL.';
    return 'Identifiant de connexion au service.';
  }

  getAuthPasswordPlaceholder(): string {
    const t = (this.authModalSource?.type || this.authModalSource?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'Mot de passe (ex: mariadb_password)';
    if (t.includes('postgres')) return 'Mot de passe (ex: postgres_password)';
    if (t.includes('sql server') || t.includes('sqlserver')) return 'Mot de passe (ex: YourStrong@Passw0rd)';
    return 'Mot de passe de la source';
  }

  getAuthPasswordHelp(): string {
    const t = (this.authModalSource?.type || this.authModalSource?.sgbd || '').toLowerCase();
    if (t.includes('iceberg') || t.includes('trino')) return 'Optionnel pour Trino / Iceberg anonyme.';
    return 'Le mot de passe sera vérifié directement auprès du serveur.';
  }

  submitAuthModal() {
    if (!this.authModalForm.username.trim()) {
      this.authModalForm.error = 'Veuillez renseigner un nom d\'utilisateur.';
      return;
    }
    this.authModalForm.isSubmitting = true;
    this.authModalForm.error = '';

    const targetSgbd = this.pendingSwitchSgbd || this.authModalSource?.sgbd || 'sqlserver';
    const testPayload = {
      ...this.authModalSource,
      sgbd: targetSgbd,
      username: this.authModalForm.username.trim(),
      password: this.authModalForm.password
    };

    this.http.post<any>('/api/explorer/sources/test', testPayload).subscribe({
      next: (res) => {
        this.authModalForm.isSubmitting = false;
        if (res.success) {
          const chosenSgbd = (targetSgbd || '').toLowerCase().trim();
          this.connectedSgbds[chosenSgbd] = true;
          this.connectedSgbds[this.ingestSgbd.toLowerCase().trim()] = true;
          if (this.authModalSource) {
            this.authModalSource.status = 'CONNECTED';
            this.authModalSource.statusLabel = 'Connectée';
            this.authModalSource.statusDesc = 'Connexion rétablie avec succès';
            this.authModalSource.lastTest = 'À l\'instant';
            this.authModalSource.username = this.authModalForm.username.trim();
            if (res.serverVersion) this.authModalSource.serverVersion = res.serverVersion;
            if (res.responseTimeMs) this.authModalSource.responseTimeMs = res.responseTimeMs;
          }

          this.sourcesList.forEach(s => {
            const sSgbd = (s.sgbd || '').toLowerCase().trim();
            const sId = (s.id || '').toLowerCase().trim();
            if (sId === this.authModalSource?.id || sSgbd === chosenSgbd) {
              s.status = 'CONNECTED';
              s.statusLabel = 'Connectée';
              s.statusDesc = 'Connexion rétablie avec succès';
              s.lastTest = 'À l\'instant';
              s.username = this.authModalForm.username.trim();
            }
          });

          this.fetchSources();

          const action = this.authModalAction;
          const src = this.authModalSource;
          this.closeAuthModal();

          if (action === 'explore') {
            this.selectedSgbd = chosenSgbd;
            this.selectedDatabase = src?.database || (chosenSgbd === 'trino' ? 'ceph' : 'app_db');
            this.explorerSubTab = 'tables';
            this.selectSgbd(chosenSgbd);
          } else if (action === 'ingest') {
            this.loadIngestTables(this.ingestSgbd, true);
          }
        } else {
          this.authModalForm.error = res.message || 'Identifiants refusés par le serveur.';
        }
      },
      error: (err) => {
        this.authModalForm.isSubmitting = false;
        this.authModalForm.error = err.error?.error || err.message || 'Erreur lors de la tentative de connexion.';
      }
    });
  }

  handleAuthModalSuccess(event: { source: any; action: 'test' | 'explore' | 'ingest'; targetSgbd: string; username: string; response: any }) {
    const chosenSgbd = (event.targetSgbd || '').toLowerCase().trim();
    this.connectedSgbds[chosenSgbd] = true;
    this.connectedSgbds[this.ingestSgbd.toLowerCase().trim()] = true;

    if (this.authModalSource) {
      this.authModalSource.status = 'CONNECTED';
      this.authModalSource.statusLabel = 'Connectée';
      this.authModalSource.statusDesc = 'Connexion rétablie avec succès';
      this.authModalSource.lastTest = 'À l\'instant';
      this.authModalSource.username = event.username;
      if (event.response.serverVersion) this.authModalSource.serverVersion = event.response.serverVersion;
      if (event.response.responseTimeMs) this.authModalSource.responseTimeMs = event.response.responseTimeMs;
    }

    this.sourcesList.forEach(s => {
      const sSgbd = (s.sgbd || '').toLowerCase().trim();
      const sId = (s.id || '').toLowerCase().trim();
      if (sId === this.authModalSource?.id || sSgbd === chosenSgbd) {
        s.status = 'CONNECTED';
        s.statusLabel = 'Connectée';
        s.statusDesc = 'Connexion rétablie avec succès';
        s.lastTest = 'À l\'instant';
        s.username = event.username;
      }
    });

    this.fetchSources();

    const action = event.action;
    const src = event.source;
    this.closeAuthModal();

    if (action === 'explore') {
      this.selectedSgbd = chosenSgbd;
      this.selectedDatabase = src?.database || (chosenSgbd === 'trino' ? 'ceph' : 'app_db');
      this.explorerSubTab = 'tables';
      this.selectSgbd(chosenSgbd);
    } else if (action === 'ingest') {
      this.loadIngestTables(this.ingestSgbd, true);
    }
  }

  exploreSource(src: any) {
    this.explorerSubTab = 'tables';
    let sgbd = src.sgbd || 'sqlserver';
    if (!sgbd) {
      const t = (src.type || '').toLowerCase();
      if (t.includes('postgres')) sgbd = 'postgres';
      else if (t.includes('maria') || t.includes('mysql')) sgbd = 'mariadb';
      else if (t.includes('iceberg') || t.includes('trino') || t.includes('ceph')) sgbd = 'trino';
      else sgbd = 'sqlserver';
    }
    this.selectedSgbd = sgbd;
    this.selectedDatabase = src.database || 'app_db';
    this.selectSgbd(sgbd);
  }

  // ===== Explorer =====
  selectSgbd(id: string) {
    this.selectedSgbd = id;
    this.selectedTable = ''; this.sqlServerTables = []; this.selectedTableSchema = [];
    this.queryResults = []; this.queryColumns = []; this.sqlServerTotalRows = 0; this.sqlServerOffset = 0;
    if (id === 'postgres') { this.selectedDatabase = 'app_db'; this.currentSchema = 'public'; this.sqlServerDirectQuery = 'SELECT id, name, email, country, created_at FROM public.users LIMIT 50;'; }
    else if (id === 'mariadb') { this.selectedDatabase = 'app_db'; this.currentSchema = 'app_db'; this.sqlServerDirectQuery = 'SELECT * FROM mariadb_products LIMIT 50;'; }
    else if (id === 'trino') { this.selectedDatabase = 'ceph'; this.currentSchema = 'datalake'; this.sqlServerDirectQuery = 'SELECT order_status, count(*) AS nb\nFROM ceph.datalake.olist_orders\nGROUP BY order_status ORDER BY nb DESC;'; }
    else { this.selectedDatabase = 'app_db'; this.currentSchema = 'dbo'; this.sqlServerDirectQuery = 'SELECT TOP 50 * FROM dbo.olist_orders ORDER BY order_id DESC;'; }

    if (!this.isSgbdDisconnected(id)) {
      this.fetchDatabases();
    }
  }

  fetchDatabases() {
    this.isLoadingDatabases = true; this.queryError = '';
    this.http.get<any[]>(`/api/explorer/${this.selectedSgbd}/databases`).subscribe({
      next: dbs => {
        this.databaseList = dbs; this.isLoadingDatabases = false;
        if (dbs.length > 0) {
          const match = dbs.find(d => (d.name || d) === this.selectedDatabase) || dbs[0];
          this.selectedDatabase = match.name || match;
          this.fetchSqlServerTables();
        }
      },
      error: err => { this.isLoadingDatabases = false; this.queryError = err.error?.error || err.message; }
    });
  }

  selectDatabase(name: string) {
    this.selectedDatabase = name; this.selectedTable = ''; this.sqlServerTables = [];
    this.queryResults = []; this.queryColumns = []; this.sqlServerTotalRows = 0; this.sqlServerOffset = 0;
    this.fetchSqlServerTables();
  }

  fetchSqlServerTables() {
    this.isLoadingTables = true; this.queryError = '';
    this.http.get<any[]>(`/api/explorer/${this.selectedSgbd}/databases/${this.selectedDatabase}/tables`).subscribe({
      next: tables => {
        this.sqlServerTables = tables; this.isLoadingTables = false;
        if (tables.length > 0 && !this.selectedTable) {
          const def = tables.find(t => t.table_name === 'olist_orders' || t.table_name === 'users' || t.table_name === 'mariadb_products') || tables[0];
          this.selectTable(def);
        }
      },
      error: err => { this.queryError = err.error?.error || err.message; this.isLoadingTables = false; }
    });
  }

  selectTable(t: any) {
    const name = typeof t === 'string' ? t : t.table_name;
    const schema = (typeof t === 'object' && t.schema_name) ? t.schema_name : this.currentSchema;
    this.selectedTable = name; this.currentSchema = schema; this.sqlServerOffset = 0;
    this.isLoadingSchema = true; this.selectedColumns = {}; this.selectAllColumns = true;
    this.http.get<any[]>(`/api/explorer/${this.selectedSgbd}/databases/${this.selectedDatabase}/tables/${name}/schema?schema=${schema}`).subscribe({
      next: s => { this.selectedTableSchema = s; s.forEach(c => this.selectedColumns[c.column_name] = true); this.isLoadingSchema = false; this.loadSelectedTableData(); },
      error: err => { this.queryError = err.error?.error || err.message; this.isLoadingSchema = false; }
    });
  }

  toggleSelectAllColumns() {
    this.selectAllColumns = !this.selectAllColumns;
    this.selectedTableSchema.forEach(c => this.selectedColumns[c.column_name] = this.selectAllColumns);
    this.loadSelectedTableData();
  }

  onColumnCheckboxChange() {
    this.selectAllColumns = this.selectedTableSchema.every(c => this.selectedColumns[c.column_name]);
    this.loadSelectedTableData();
  }

  getSelectedColumnList(): string[] { return Object.keys(this.selectedColumns).filter(k => this.selectedColumns[k]); }

  loadSelectedTableData() {
    if (!this.selectedTable) return;
    this.isLoadingQuery = true; this.queryError = '';
    const cols = this.getSelectedColumnList();
    const t = performance.now();
    this.http.post<any>(`/api/explorer/${this.selectedSgbd}/databases/${this.selectedDatabase}/table-data`, {
      table: this.selectedTable, schema: this.currentSchema,
      columns: cols.length > 0 ? cols : null, limit: this.sqlServerLimit, offset: this.sqlServerOffset
    }).subscribe({
      next: d => {
        this.queryExecutionTime = Math.round(performance.now() - t);
        this.queryResults = d.rows || []; this.sqlServerTotalRows = d.totalRows || 0;
        this.queryColumns = cols.length > 0 ? cols : (this.queryResults.length > 0 ? Object.keys(this.queryResults[0]) : []);
        this.isLoadingQuery = false;
      },
      error: err => { this.queryExecutionTime = Math.round(performance.now() - t); this.queryError = err.error?.error || err.message; this.isLoadingQuery = false; }
    });
  }

  nextPage() { if (this.sqlServerOffset + this.sqlServerLimit < this.sqlServerTotalRows) { this.sqlServerOffset += this.sqlServerLimit; this.loadSelectedTableData(); } }
  prevPage() { if (this.sqlServerOffset > 0) { this.sqlServerOffset -= this.sqlServerLimit; this.loadSelectedTableData(); } }

  executeCustomSqlServerQuery() {
    if (!this.sqlServerDirectQuery.trim()) return;
    this.isLoadingQuery = true; this.queryError = '';
    const t = performance.now();
    this.http.post<any[]>(`/api/explorer/${this.selectedSgbd}/databases/${this.selectedDatabase}/query`, { query: this.sqlServerDirectQuery }).subscribe({
      next: d => { this.queryExecutionTime = Math.round(performance.now() - t); this.queryResults = d; this.queryColumns = d.length > 0 ? Object.keys(d[0]) : []; this.isLoadingQuery = false; },
      error: err => { this.queryExecutionTime = Math.round(performance.now() - t); this.queryError = err.error?.error || err.message; this.isLoadingQuery = false; }
    });
  }

  // ===== Console SQL =====
  loadCephParquetQueryConsole() {
    this.customQuery = `SELECT \n    o.order_status,\n    count(*) AS nb_commandes,\n    round(sum(p.payment_value), 2) AS total_ca\nFROM ceph.datalake.olist_orders o\nJOIN ceph.datalake.olist_order_payments p ON o.order_id = p.order_id\nGROUP BY o.order_status\nORDER BY total_ca DESC`;
  }

  loadCrossQueryConsole() {
    this.customQuery = `SELECT \n    u.id AS user_id,\n    u.name AS user_name,\n    u.country,\n    o.order_id,\n    o.product_name,\n    o.amount\nFROM postgres.public.users u\nJOIN sqlserver.dbo.orders o ON u.id = o.user_id\nORDER BY o.amount DESC`;
  }

  loadIcebergFilesQueryConsole() {
    this.customQuery = `SELECT file_format, record_count, file_size_in_bytes, file_path\nFROM iceberg.datalake."orders_iceberg$files"`;
  }

  executeCustomQuery() {
    if (!this.customQuery.trim()) return;
    this.isLoadingQuery = true; this.queryError = '';
    const t = performance.now();
    let q = this.customQuery.trim();
    while (q.endsWith(';')) q = q.substring(0, q.length - 1).trim();
    this.http.post<any[]>('/api/trino/query', { query: q }).subscribe({
      next: d => { this.queryExecutionTime = Math.round(performance.now() - t); this.queryResults = d; this.queryColumns = d.length > 0 ? Object.keys(d[0]) : []; this.isLoadingQuery = false; },
      error: err => { this.queryExecutionTime = Math.round(performance.now() - t); this.queryError = err.error?.error || err.message; this.queryResults = []; this.queryColumns = []; this.isLoadingQuery = false; }
    });
  }

  loadCephParquetQuery() { this.setTab('console'); this.loadCephParquetQueryConsole(); this.executeCustomQuery(); }

  // ===== Ingestion =====
  get estimatedBatches(): number {
    const match = this.ingestTableOptions.find(t => t.name === this.ingestTable);
    const total = match?.rowCount || 50000;
    return Math.max(1, Math.ceil(total / (this.ingestBatchSize || 10000)));
  }

  onIngestSgbdChange(sgbdId: string) {
    this.ingestSgbd = sgbdId;
    const cfg = this.ingestSgbdList.find(s => s.id === sgbdId) || this.ingestSgbdList[0];
    this.ingestDatabase = cfg.database;
    this.ingestSchema = cfg.schema;
    this.loadIngestTables(sgbdId, true);
  }

  onIngestTableChange(tableName: string) {
    this.ingestTable = tableName;
    const low = tableName.toLowerCase();
    if (low.includes('order')) {
      this.currentPartitionColumn = 'order_status';
    } else if (low.includes('user') || low.includes('customer')) {
      this.currentPartitionColumn = 'country';
    } else if (low.includes('product') || low.includes('item')) {
      this.currentPartitionColumn = 'category';
    } else if (low.includes('log') || low.includes('event')) {
      this.currentPartitionColumn = 'event_type';
    } else {
      this.currentPartitionColumn = 'ingest_date';
    }
    if (this.ingestPartitionBy !== 'ingest_date' && this.ingestPartitionBy !== 'none') {
      this.ingestPartitionBy = this.currentPartitionColumn;
    }
  }

  loadIngestTables(sgbdId: string, autoSelectFirst = true) {
    this.isLoadingIngestTables = true;
    const cfg = this.ingestSgbdList.find(s => s.id === sgbdId) || this.ingestSgbdList[0];
    this.http.get<any[]>(`/api/explorer/${sgbdId}/databases/${cfg.database}/tables`).subscribe({
      next: (tables) => {
        this.isLoadingIngestTables = false;
        if (tables && tables.length > 0) {
          this.ingestTableOptions = tables.map(t => ({
            name: t.table_name || t.name,
            schema: t.table_schema || t.schema || cfg.schema,
            rowCount: t.row_count || t.rowCount || 0
          }));
          this.availableTables = this.ingestTableOptions.map(t => t.name);
          if (autoSelectFirst || !this.ingestTableOptions.some(t => t.name === this.ingestTable)) {
            const def = this.ingestTableOptions.find(t => t.name === cfg.defaultTable) || this.ingestTableOptions[0];
            this.onIngestTableChange(def.name);
          }
        } else {
          this.fallbackIngestTables(sgbdId, autoSelectFirst);
        }
      },
      error: () => {
        this.isLoadingIngestTables = false;
        this.fallbackIngestTables(sgbdId, autoSelectFirst);
      }
    });
  }

  fallbackIngestTables(sgbdId: string, autoSelectFirst = true) {
    const cfg = this.ingestSgbdList.find(s => s.id === sgbdId) || this.ingestSgbdList[0];
    if (sgbdId === 'postgres') {
      this.ingestTableOptions = [
        { name: 'users', schema: 'public', rowCount: 15000 },
        { name: 'data_sources', schema: 'public', rowCount: 7 },
        { name: 'iceberg_tables', schema: 'public', rowCount: 12 },
        { name: 'iceberg_namespace_properties', schema: 'public', rowCount: 4 }
      ];
    } else if (sgbdId === 'mariadb') {
      this.ingestTableOptions = [
        { name: 'mariadb_products', schema: 'app_db', rowCount: 50000 },
        { name: 'mariadb_inventory', schema: 'app_db', rowCount: 25000 },
        { name: 'mariadb_sales_events', schema: 'app_db', rowCount: 120000 },
        { name: 'mariadb_suppliers', schema: 'app_db', rowCount: 1500 }
      ];
    } else {
      this.ingestTableOptions = [
        { name: 'olist_orders', schema: 'dbo', rowCount: 99441 },
        { name: 'olist_order_payments', schema: 'dbo', rowCount: 103886 },
        { name: 'olist_customers', schema: 'dbo', rowCount: 99441 },
        { name: 'olist_products', schema: 'dbo', rowCount: 32951 },
        { name: 'olist_order_items', schema: 'dbo', rowCount: 112650 },
        { name: 'olist_sellers', schema: 'dbo', rowCount: 3095 }
      ];
    }
    this.availableTables = this.ingestTableOptions.map(t => t.name);
    if (autoSelectFirst || !this.ingestTableOptions.some(t => t.name === this.ingestTable)) {
      const def = this.ingestTableOptions.find(t => t.name === cfg.defaultTable) || this.ingestTableOptions[0];
      this.onIngestTableChange(def.name);
    }
  }

  fetchIngestionHistory() {
    this.isLoadingHistory = true;
    this.http.get<any[]>('/api/ingestion/history').subscribe({
      next: d => { this.ingestionHistory = d; this.isLoadingHistory = false; },
      error: () => this.isLoadingHistory = false
    });
  }

  startIngestion() {
    if (!this.ingestTable) return;
    if (!this.isSgbdConnected(this.ingestSgbd)) {
      this.ingestionError = `Impossible de lancer l'ingestion : le SGBD '${this.getSgbdDisplayName(this.ingestSgbd)}' est déconnecté. Veuillez vous authentifier pour autoriser l'extraction.`;
      this.connectIngestSgbd();
      return;
    }
    this.isIngesting = true; this.ingestionError = ''; this.ingestionResult = null;
    this.http.post<any>('/api/ingestion/extract', {
      sgbd: this.ingestSgbd,
      database: this.ingestDatabase,
      schema: this.ingestSchema,
      tableName: this.ingestTable,
      batchSize: this.ingestBatchSize,
      targetBucket: this.ingestBucket,
      s3Prefix: `${this.ingestPrefix}${this.ingestTable}`,
      orderBy: this.ingestOrderBy.trim() || null,
      partitionBy: this.ingestPartitionBy
    }).subscribe({
      next: res => { this.isIngesting = false; this.ingestionResult = res; this.fetchIngestionHistory(); this.fetchS3Files(); },
      error: err => { this.isIngesting = false; this.ingestionError = err.error?.error || err.message; }
    });
  }

  // ===== S3 Browser =====
  fetchS3Files(prefix?: string) {
    if (prefix !== undefined) {
      this.s3Prefix = prefix;
    }
    this.isLoadingS3Files = true;
    this.http.get<any>(`/api/ingestion/s3-files?prefix=${encodeURIComponent(this.s3Prefix)}&bucket=${encodeURIComponent(this.s3Bucket)}`).subscribe({
      next: r => { this.s3Files = r.files || []; this.isLoadingS3Files = false; },
      error: () => this.isLoadingS3Files = false
    });
  }

  previewParquet(key: string) {
    this.isLoadingParquetPreview = true; this.parquetPreviewError = ''; this.selectedParquetPreview = null;
    this.http.get<any>(`/api/ingestion/preview-parquet?key=${encodeURIComponent(key)}`).subscribe({
      next: d => { this.selectedParquetPreview = d; this.isLoadingParquetPreview = false; },
      error: err => { this.parquetPreviewError = err.error?.error || err.message; this.isLoadingParquetPreview = false; }
    });
  }

  closeParquetPreview() { this.selectedParquetPreview = null; this.parquetPreviewError = ''; }

  // ===== Lineage Drawer =====
  openLineageDrawer(job: any) { this.lineageJob = job; this.showLineageDrawer = true; }
  closeLineageDrawer() { this.showLineageDrawer = false; this.lineageJob = null; }
}
