"""Owner-operated OAuth renewal. Secrets stay in memory, never in logs/files.

Run: python renovar_blogger.py
Select the ORIGINAL desktop OAuth client JSON. The owner completes consent and
copies the resulting refresh token into GitHub's GOOGLE_REFRESH_TOKEN secret.
No Blogger content is created or published by this helper.
"""
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import secrets
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen
import webbrowser

CLIENT_ID = '20648587919-tjn2raesam7h4ttt8c04s2kif0q83hst.apps.googleusercontent.com'
SCOPE = 'https://www.googleapis.com/auth/blogger'
BLOG_ID = '2588723661486266159'


def main():
    window = tk.Tk()
    window.title('Money Meets AI — renovar Blogger')
    window.geometry('650x370')
    window.resizable(False, False)
    status = tk.StringVar(value='Selecciona el JSON original del cliente de escritorio. No pegues claves en el chat.')
    token_value = tk.StringVar()
    tk.Label(window, text='Renovación privada de Blogger', font=('Segoe UI', 16, 'bold')).pack(pady=15)
    tk.Label(window, textvariable=status, wraplength=600, justify='left').pack(padx=25, pady=12)
    tk.Label(window, text='El archivo no se sube. El permiso se intercambia solo con Google.\nNo se crean ni publican artículos.', justify='left').pack(pady=6)
    field = tk.Entry(window, textvariable=token_value, show='•', width=77)
    field.pack(padx=20, pady=12)
    alive = threading.Event()
    alive.set()

    def display(text):
        if alive.is_set():
            window.after(0, status.set, text)

    def close():
        alive.clear()
        try:
            window.clipboard_clear()
        except tk.TclError:
            pass
        token_value.set('')
        window.destroy()

    def copy():
        value = token_value.get()
        if value:
            window.clipboard_clear()
            window.clipboard_append(value)
            status.set('Copiado durante 3 minutos. En GitHub edita GOOGLE_REFRESH_TOKEN, pega y guarda. Nunca lo pegues en el chat.')
            window.after(180000, window.clipboard_clear)

    def begin():
        path = filedialog.askopenfilename(title='JSON original del cliente OAuth de escritorio', filetypes=[('JSON', '*.json')])
        if not path:
            return
        try:
            with open(path, encoding='utf-8') as stream:
                client = json.load(stream)['installed']
            if client['client_id'] != CLIENT_ID or not client.get('client_secret'):
                raise ValueError('client mismatch')
        except Exception:
            messagebox.showerror('Archivo incorrecto', 'Selecciona el JSON original del cliente «Money Meets AI - Publicador», tipo Escritorio. No se leyó ni imprimió ninguna clave.')
            return
        start_button.config(state='disabled')
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
        state = secrets.token_urlsafe(32)
        received = {}

        class Callback(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                parsed = urlparse(self.path)
                query = parse_qs(parsed.query)
                valid = parsed.path == '/callback' and secrets.compare_digest(query.get('state', [''])[0], state)
                if valid:
                    received['code'] = query.get('code', [''])[0]
                    received['done'] = True
                self.send_response(200 if valid else 400)
                self.send_header('Content-Type', 'text/plain; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                self.wfile.write(('Puedes cerrar esta pestaña y volver a la ventana de renovación.' if valid else 'Solicitud no válida.').encode('utf-8'))

        server = HTTPServer(('127.0.0.1', 0), Callback)
        server.timeout = 1
        redirect = 'http://127.0.0.1:' + str(server.server_port) + '/callback'
        authorization_url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode({
            'client_id': CLIENT_ID, 'redirect_uri': redirect, 'response_type': 'code',
            'scope': SCOPE, 'access_type': 'offline', 'prompt': 'consent',
            'state': state, 'code_challenge': challenge, 'code_challenge_method': 'S256'})

        def renew():
            try:
                deadline = time.monotonic() + 600
                while alive.is_set() and not received.get('done') and time.monotonic() < deadline:
                    server.handle_request()
                server.server_close()
                if not received.get('code'):
                    display('Consentimiento cancelado o tiempo agotado. Cierra y vuelve a abrir para reintentar.')
                    return
                payload = urlencode({'client_id': CLIENT_ID, 'client_secret': client['client_secret'],
                    'code': received.pop('code'), 'code_verifier': verifier,
                    'redirect_uri': redirect, 'grant_type': 'authorization_code'}).encode()
                with urlopen(Request('https://oauth2.googleapis.com/token', data=payload), timeout=30) as response:
                    credentials = json.load(response)
                if not credentials.get('refresh_token'):
                    raise ValueError('no refresh token')
                if credentials.get('refresh_token_expires_in', 999999999) <= 7 * 86400:
                    display('Google sigue entregando un permiso corto. No actives la programación; comprueba que la app está en Producción.')
                    return
                request = Request('https://www.googleapis.com/blogger/v3/blogs/' + BLOG_ID,
                                  headers={'Authorization': 'Bearer ' + credentials['access_token']})
                with urlopen(request, timeout=30) as response:
                    blog = json.load(response)
                if urlparse(blog['url']).hostname != 'moneymeets-ai.blogspot.com':
                    raise ValueError('wrong blog')
                if alive.is_set():
                    window.after(0, token_value.set, credentials['refresh_token'])
                    display('Permiso nuevo comprobado con Money Meets AI. Cópialo al secreto GOOGLE_REFRESH_TOKEN de GitHub. El resto de los secretos no cambia.')
            except Exception:
                # Never expose tokens, authorization codes, request payloads or HTTP bodies.
                display('No se pudo completar la renovación. No se publicaron artículos ni se imprimieron credenciales. Cierra y reintenta con el JSON correcto.')
            finally:
                server.server_close()

        status.set('Completa el consentimiento de Google en el navegador y vuelve aquí. Solo se solicita el alcance Blogger ya autorizado.')
        threading.Thread(target=renew, daemon=True).start()
        # This is invoked by the OWNER's button, not by unattended browser automation.
        webbrowser.open(authorization_url)

    start_button = tk.Button(window, text='Seleccionar JSON y renovar con Google', command=begin)
    start_button.pack(pady=5)
    tk.Button(window, text='Copiar permiso nuevo para GitHub', command=copy).pack(pady=5)
    tk.Button(window, text='Cerrar y borrar de esta ventana', command=close).pack(pady=5)
    window.protocol('WM_DELETE_WINDOW', close)
    window.mainloop()


if __name__ == '__main__':
    main()
