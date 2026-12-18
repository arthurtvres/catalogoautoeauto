---
name: testar-no-navegador
description: Como testar telas e rotas do AT de verdade — usuário temporário, login por fetch, browser do app, interceptar envios para não mandar nada, limpeza. Usar antes de dizer que uma mudança de tela ou rota funciona.
---

# Testar no navegador

1. Conferir se está tudo de pé: `curl http://127.0.0.1:8000/saude` e `http://localhost:5173/`.
2. Lint/build: `cd frontend && npx eslint src && npx vite build`.
3. Usuário temporário (nunca usar a senha do Arthur):
   ```
   cd backend && ./.venv/Scripts/python -c "
   import secrets; from app.modules.usuarios import service
   s=secrets.token_urlsafe(16); service.criar_usuario('Teste','teste.login@at.test',s,'admin'); print(s)"
   ```
   (`'operador'` para testar permissões.)
4. No browser do app, em `http://localhost:5173/?v=N` (N novo a cada vez, contra cache):
   `fetch("/api/auth/login",{method:"POST",credentials:"include",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,senha})})`
   e recarregar.
5. **Não mandar nada real sem o Arthur pedir**: para testar botões de envio, trocar
   `window.fetch` por um que intercepta a rota (`/arquivo`, `/whatsapp/...`) e devolve erro falso.
6. Arquivo em `<input type=file>`: `DataTransfer` + `dispatchEvent(new Event('change',{bubbles:true}))`.
7. Limpar no fim:
   ```
   update envio set usuario_id=null where usuario_id in (select id from usuario where email='teste.login@at.test');
   delete from usuario where email='teste.login@at.test';
   ```
   e `POST /api/auth/logout`.
8. Teste com o celular (WhatsApp) quem faz é o Arthur: pedir para ele mandar/receber.
