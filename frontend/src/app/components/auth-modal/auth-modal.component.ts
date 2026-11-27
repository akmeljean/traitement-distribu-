import { Component, Input, Output, EventEmitter, OnChanges, SimpleChanges } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-auth-modal',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './auth-modal.component.html',
  styleUrls: ['./auth-modal.component.css']
})
export class AuthModalComponent implements OnChanges {
  @Input() show: boolean = false;
  @Input() source: any = null;
  @Input() action: 'test' | 'explore' | 'ingest' = 'test';
  @Input() pendingSwitchSgbd: string | null = null;

  @Output() close = new EventEmitter<void>();
  @Output() authSuccess = new EventEmitter<{
    source: any;
    action: 'test' | 'explore' | 'ingest';
    targetSgbd: string;
    username: string;
    response: any;
  }>();

  form = {
    username: '',
    password: '',
    showPassword: false,
    isSubmitting: false,
    error: ''
  };

  constructor(private http: HttpClient) {}

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['show'] && this.show && this.source) {
      this.initForm();
    }
  }

  initForm(): void {
    const t = (this.source?.type || this.source?.sgbd || '').toLowerCase();
    let defaultUser = this.source?.username || '';
    let defaultPass = '';
    if (t.includes('maria')) {
      defaultUser = defaultUser || 'root';
      defaultPass = 'mariadb_password';
    } else if (t.includes('postgres')) {
      defaultUser = defaultUser || 'postgres';
      defaultPass = 'postgres_password';
    } else if (t.includes('sqlserver') || t.includes('mssql')) {
      defaultUser = defaultUser || 'sa';
      defaultPass = 'YourStrong@Passw0rd';
    } else if (t.includes('trino')) {
      defaultUser = defaultUser || 'admin';
    }
    this.form = {
      username: defaultUser,
      password: defaultPass,
      showPassword: false,
      error: '',
      isSubmitting: false
    };
  }

  onClose(): void {
    this.form.isSubmitting = false;
    this.form.error = '';
    this.close.emit();
  }

  getAuthUsernamePlaceholder(): string {
    const t = (this.source?.type || this.source?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'ex: root ou maria_user';
    if (t.includes('postgres')) return 'ex: postgres';
    if (t.includes('sqlserver') || t.includes('mssql')) return 'ex: sa ou erp_user';
    return 'Nom d\'utilisateur';
  }

  getAuthUsernameHelp(): string {
    const t = (this.source?.type || this.source?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'Compte MariaDB ayant les droits sur la base.';
    if (t.includes('postgres')) return 'Rôle PostgreSQL autorisé sur app_db.';
    if (t.includes('sqlserver') || t.includes('mssql')) return 'Compte système SQL Server (ex: sa).';
    return 'Identifiant pour la session de données.';
  }

  getAuthPasswordPlaceholder(): string {
    const t = (this.source?.type || this.source?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'mariadb_password';
    if (t.includes('postgres')) return 'postgres_password';
    if (t.includes('sqlserver') || t.includes('mssql')) return 'YourStrong@Passw0rd';
    return 'Mot de passe de la source';
  }

  getAuthPasswordHelp(): string {
    const t = (this.source?.type || this.source?.sgbd || '').toLowerCase();
    if (t.includes('maria')) return 'Mot de passe configuré pour l\'instance MariaDB (ex: mariadb_password).';
    if (t.includes('postgres')) return 'Mot de passe du rôle PostgreSQL (ex: postgres_password).';
    if (t.includes('sqlserver') || t.includes('mssql')) return 'Mot de passe SA de SQL Server (ex: YourStrong@Passw0rd).';
    return 'Ce mot de passe est utilisé pour valider la connexion et initier le token de session.';
  }

  submit(): void {
    if (!this.form.username.trim()) {
      this.form.error = 'Veuillez renseigner un nom d\'utilisateur.';
      return;
    }
    this.form.isSubmitting = true;
    this.form.error = '';

    const targetSgbd = this.pendingSwitchSgbd || this.source?.sgbd || 'sqlserver';
    const testPayload = {
      ...this.source,
      sgbd: targetSgbd,
      username: this.form.username.trim(),
      password: this.form.password
    };

    this.http.post<any>('/api/explorer/sources/test', testPayload).subscribe({
      next: (res) => {
        this.form.isSubmitting = false;
        if (res.success) {
          this.authSuccess.emit({
            source: this.source,
            action: this.action,
            targetSgbd: targetSgbd,
            username: this.form.username.trim(),
            response: res
          });
        } else {
          this.form.error = res.message || 'Identifiants refusés par le serveur.';
        }
      },
      error: (err) => {
        this.form.isSubmitting = false;
        this.form.error = err.error?.error || err.message || 'Erreur lors de la tentative de connexion.';
      }
    });
  }
}
