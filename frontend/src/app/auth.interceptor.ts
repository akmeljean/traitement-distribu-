import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { catchError, switchMap, throwError } from 'rxjs';

let isRefreshing = false;

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const http = inject(HttpClient);

  // Ne pas ajouter de token pour les endpoints d'authentification
  if (req.url.includes('/api/auth/login') || req.url.includes('/api/auth/register') || req.url.includes('/api/auth/refresh')) {
    return next(req);
  }

  const token = localStorage.getItem('app_token') || sessionStorage.getItem('app_token');

  let authReq = req;
  if (token) {
    authReq = req.clone({
      setHeaders: {
        Authorization: `Bearer ${token}`
      }
    });
  }

  return next(authReq).pipe(
    catchError((error: HttpErrorResponse) => {
      if ((error.status === 401 || error.status === 403) && !req.url.includes('/api/auth/')) {
        const refreshToken = localStorage.getItem('app_refresh_token') || sessionStorage.getItem('app_refresh_token');

        if (refreshToken && !isRefreshing) {
          isRefreshing = true;

          return http.post<any>('/api/auth/refresh', { refreshToken }).pipe(
            switchMap((res) => {
              isRefreshing = false;
              if (res.accessToken) {
                const storage = localStorage.getItem('app_token') ? localStorage : sessionStorage;
                storage.setItem('app_token', res.accessToken);
                if (res.refreshToken) {
                  storage.setItem('app_refresh_token', res.refreshToken);
                }

                // Rejouer la requête d'origine avec le nouveau token
                const retryReq = req.clone({
                  setHeaders: {
                    Authorization: `Bearer ${res.accessToken}`
                  }
                });
                return next(retryReq);
              }
              return throwError(() => error);
            }),
            catchError((refreshErr) => {
              isRefreshing = false;
              // Session expirée définitivement : déconnecter proprement
              localStorage.removeItem('app_token');
              localStorage.removeItem('app_refresh_token');
              localStorage.removeItem('app_user');
              sessionStorage.clear();
              window.location.reload();
              return throwError(() => refreshErr);
            })
          );
        } else if (!isRefreshing) {
          // Aucun refresh token valide : session expirée
          localStorage.removeItem('app_token');
          localStorage.removeItem('app_refresh_token');
          localStorage.removeItem('app_user');
          sessionStorage.clear();
          window.location.reload();
        }
      }
      return throwError(() => error);
    })
  );
};
