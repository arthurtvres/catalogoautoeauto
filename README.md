# Catálogo Interno

Catálogo interno de produtos para uso da equipe da Auto e Auto e da AutoLeve.
Acesso restrito, somente com login.

## Rodar de novo (computador novo ou pasta perdida)

1. Baixe o projeto:

   ```
   git clone https://github.com/arthurtvres/catalogoautoeauto
   ```

2. Em cada pasta (`backend` e `frontend`) há um arquivo `.env.example`.
   Copie para `.env` (no `backend`) e `.env.local` (no `frontend`) e preencha com os
   valores guardados em local seguro. Esses valores **não** ficam neste repositório.

3. Backend (pasta `backend`):

   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python -m uvicorn app.main:app --reload
   ```

4. Frontend (pasta `frontend`):

   ```
   npm install
   npm run dev
   ```

O passo a passo completo de recuperação (contas, endereços, agendamentos) está num
arquivo privado, guardado fora do GitHub.
