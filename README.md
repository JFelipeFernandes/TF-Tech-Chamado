# HelpDesk TI — TF TECH
Sistema de chamados online com envio automático de e-mail no modelo padrão.

---

## ⚡ PASSO 1 — Configurar o e-mail (app.py)

Abra o arquivo `app.py` e edite as linhas 9 a 16:

```python
SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT     = 587
SMTP_USER     = "seuemail@gmail.com"        # seu Gmail remetente
SMTP_PASSWORD = "xxxx xxxx xxxx xxxx"       # senha de app (16 dígitos)
EMAIL_TO      = "ti@suaempresa.com.br"      # quem recebe os chamados
EMPRESA_NOME  = "TF TECH LTDA"
EMPRESA_END   = "Rua Guilhermino Resende, 321 – Aracaju/SE"
EMPRESA_FONE  = "79 9992-88918"
EMPRESA_EMAIL = "teste@teste.com.br"
```

### Como gerar a senha de app do Gmail:
1. Acesse: https://myaccount.google.com/security
2. Ative **Verificação em 2 etapas** (obrigatório)
3. Clique em **"Senhas de app"** → selecione "Outro" → nomeie "HelpDesk"
4. Copie a senha gerada (16 caracteres) e cole em `SMTP_PASSWORD`

---

## 🖥️ PASSO 2 — Testar localmente

```bash
pip install flask
python app.py
```
Acesse: **http://localhost:5000**

---

## 🌐 PASSO 3 — Colocar online (escolha uma opção)

### ✅ OPÇÃO A — PythonAnywhere (gratuita, recomendada para iniciantes)

1. Crie conta gratuita em: https://www.pythonanywhere.com
2. No painel, clique em **"Files"** → faça upload da pasta `helpdesk/`
   (ou use o console Bash para clonar do GitHub)
3. No painel, clique em **"Web"** → **"Add a new web app"**
4. Escolha **Flask** → Python 3.10
5. Em **"Source code"**, aponte para `/home/SEU_USUARIO/helpdesk`
6. Em **"WSGI configuration file"**, edite para:
   ```python
   import sys
   sys.path.insert(0, '/home/SEU_USUARIO/helpdesk')
   from app import app as application
   ```
7. Clique em **"Reload"** → URL pública: `https://SEU_USUARIO.pythonanywhere.com`

> ⚠️ No plano gratuito do PythonAnywhere, o SMTP do Gmail pode ser bloqueado.
> Use a conta gratuita para testes e o plano pago ($5/mês) para produção.

---

### ✅ OPÇÃO B — Railway (gratuita, mais fácil, SMTP liberado)

1. Crie conta em: https://railway.app (login com GitHub)
2. Clique em **"New Project"** → **"Deploy from GitHub"**
3. Faça upload dos arquivos para um repositório GitHub:
   ```
   helpdesk/
   ├── app.py
   ├── requirements.txt
   └── static/
       └── index.html
   ```
4. Adicione uma variável de ambiente `PORT = 5000`
5. A URL pública é gerada automaticamente (ex: `https://helpdesk-production.up.railway.app`)

---

### ✅ OPÇÃO C — Render (gratuita, SMTP liberado)

1. Crie conta em: https://render.com
2. Novo serviço → **Web Service** → conecte seu repositório GitHub
3. Configurações:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py`
4. URL pública gerada automaticamente

---

### ✅ OPÇÃO D — VPS própria (Hostgator, Locaweb, DigitalOcean etc.)

```bash
# Instalar dependências
pip install flask gunicorn

# Rodar em produção
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Para rodar em background permanente:
nohup gunicorn -w 4 -b 0.0.0.0:5000 app:app &
```

---

## 👥 USUÁRIOS PADRÃO

| Login   | Senha | Perfil        |
|---------|-------|---------------|
| cliente | 123   | Usuário cliente |
| tecnico | 123   | Técnico TI    |
| admin   | 123   | Administrador |

### Adicionar/editar usuários (app.py):
```python
USERS = {
    "nome.sobrenome": {"pass": "senha123", "role": "client", "name": "Nome Completo"},
    "tecnico1":       {"pass": "senha456", "role": "tech",   "name": "Francisco Mayck"},
    "admin":          {"pass": "senhaAdm", "role": "admin",  "name": "Administrador"},
}
```
`role` pode ser: `client`, `tech`, `admin`

---

## 📁 ESTRUTURA

```
helpdesk/
├── app.py              ← Backend Flask (API + envio de e-mail)
├── requirements.txt    ← Dependências Python
├── tickets.json        ← Banco de dados (criado automaticamente)
├── README.md
└── static/
    └── index.html      ← Frontend completo (responsivo, desktop/tablet/mobile)
```

---

## 📧 MODELO DE E-MAIL GERADO

Ao abrir um chamado, o e-mail enviado segue exatamente o modelo:

```
DADOS DO CLIENTE
  Incidente / Cliente: IN1000001 - NOME DO CLIENTE
  Horário do Atendimento: 20/02/2026 08:32:09
  Endereço: / Cidade / Estado
  CEP: ...
  Usuário local: Loja 245

EQUIPAMENTO COM DEFEITO
  Modelo: IMPRESSORA TERMICA SI300S USB/SERIAL
  Numero de Serie: 17858369
  Etiqueta: AA180357

LAUDO DO INCIDENTE
  TROUBLESHOOTING – TRIAGEM E DIAGNOSTICO
  Temos acesso remoto: Sim
  Troubleshooting elegível: SIM
  O que está ocorrendo: ...
  SLA: > 8 horas úteis (horário comercial)
  1ª Opção – Peça: PLACA DE IMPRESSÃO...

ITENS QUE DEVEM SER LEVADOS
  * BACKUP: Opção 1 / Opção 2
  * IMAGEM: N/A
  * Ferramentas técnicas de microinformática
  * Script: Portal de Imagens
  * Drivers do modelo solicitado
  * Kit do técnico: Chave de fenda, Phillips...
```

---

## 📱 ACESSO MOBILE

O sistema é totalmente responsivo. Acesse pelo celular, tablet ou desktop
usando a URL pública gerada após o deploy.
