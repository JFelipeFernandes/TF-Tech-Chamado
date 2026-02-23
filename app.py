from flask import Flask, request, jsonify, send_from_directory
import smtplib, json, os
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

app = Flask(__name__, static_folder="static")

# ══════════════════════════════════════════════════════════
#  ⚙️  CONFIGURAÇÕES  —  edite antes de publicar
# ══════════════════════════════════════════════════════════
SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT     = 587
SMTP_USER     = "seuemail@gmail.com"        # ← remetente
SMTP_PASSWORD = "xxxx xxxx xxxx xxxx"       # ← senha de app Gmail
EMAIL_TO      = "ti@suaempresa.com.br"      # ← quem recebe
EMPRESA_NOME  = "TF TECH LTDA"
EMPRESA_END   = "Rua Guilhermino Resende, 321 – Aracaju/SE"
EMPRESA_FONE  = "79 9992-88918"
EMPRESA_EMAIL = "teste@teste.com.br"

# ── Usuários (edite/expanda conforme necessário) ─────────
USERS = {
    "cliente": {"pass": "123", "role": "client", "name": "João Silva"},
    "tecnico": {"pass": "123", "role": "tech",   "name": "Francisco Mayck Aires Fernandes"},
    "admin":   {"pass": "123", "role": "admin",  "name": "Carlos Admin"},
}
# ══════════════════════════════════════════════════════════

DB = "tickets.json"

def load():
    return json.load(open(DB, encoding="utf-8")) if os.path.exists(DB) else []

def save(d):
    json.dump(d, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def next_id():
    db = load()
    nums = [int(t["id"].replace("IN","")) for t in db if t.get("id","").startswith("IN")]
    return "IN{:07d}".format(max(nums)+1 if nums else 1000001)

def now_str():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")

# ══════════════════════════════════════════════════════════
#  📧  E-MAIL — modelo exato solicitado pelo cliente
# ══════════════════════════════════════════════════════════
def build_html(t):
    tipo   = "INCIDENTE" if t.get("type") == "incident" else "SOLICITAÇÃO"
    sla    = "> 8 horas úteis (horário comercial)" if t.get("type") == "incident" else "> 24 horas úteis (horário comercial)"
    p1     = t.get("pecaOp1","").strip() or "—"
    p2     = t.get("pecaOp2","").strip() or "—"
    p3     = t.get("pecaOp3","").strip() or "(quando há alguma possibilidade de atendimento sem utilização de peça/equipamento)"
    b1     = t.get("backupOp1","").strip() or p1
    b2     = t.get("backupOp2","").strip() or "—"
    cor    = "#cc0000" if t.get("type") == "incident" else "#1b5e20"

    # bloco de pareceres (se existirem)
    pareceres_html = ""
    for p in (t.get("pareceres") or []):
        pareceres_html += f"""
        <tr><td style="padding:8px 0;border-bottom:1px solid #ddd;font-size:13px;color:#222">
          <b style="color:#1565c0">🔧 {p['tech']}</b>
          <span style="color:#888;font-size:11px;margin-left:8px">{p['at']}</span><br>
          <span style="white-space:pre-line">{p['text']}</span>
        </td></tr>"""

    return f"""<!DOCTYPE html><html lang="pt-BR">
<head><meta charset="UTF-8">
<style>
  body{{margin:0;padding:0;background:#f0f2f5;font-family:Arial,Helvetica,sans-serif;font-size:14px;}}
  .wrap{{max-width:700px;margin:20px auto;background:#fff;border:1px solid #ddd;border-radius:6px;overflow:hidden;}}
  .hdr{{background:#0d1b2a;padding:16px 24px;}}
  .hdr-brand{{color:#00d4ff;font-size:22px;font-weight:900;letter-spacing:1px;}}
  .hdr-sub{{color:#7a8fa6;font-size:11px;font-family:monospace;margin-top:2px;}}
  .tipo{{display:inline-block;background:{cor};color:#fff;padding:4px 14px;border-radius:20px;font-size:12px;font-weight:700;float:right;margin-top:4px;}}
  .sec{{background:#1a2235;color:#00d4ff;font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;padding:7px 24px;}}
  .bloco{{padding:12px 24px;}}
  table.f{{width:100%;border-collapse:collapse;}}
  table.f td{{padding:4px 0;font-size:13px;color:#222;vertical-align:top;}}
  table.f td.l{{font-weight:700;color:#444;width:34%;padding-right:8px;white-space:nowrap;}}
  ul{{margin:6px 0;padding-left:20px;}}
  ul li{{font-size:13px;color:#222;padding:3px 0;line-height:1.6;}}
  .footer{{background:#f8f9fa;padding:12px 24px;text-align:center;font-size:11px;color:#999;border-top:1px solid #e9ecef;}}
  .alerta{{background:#fff3f3;border-left:4px solid #cc0000;padding:10px 16px;margin:0 24px 0;font-size:13px;color:#990000;font-weight:700;}}
</style>
</head>
<body><div class="wrap">

<!-- CABEÇALHO -->
<div class="hdr">
  <span class="tipo">{tipo}</span>
  <div class="hdr-brand">{EMPRESA_NOME}</div>
  <div class="hdr-sub">HELPDESK — CHAMADO ABERTO</div>
</div>

{"<div class='alerta'>⚠ INCIDENTE — Prioridade máxima. SLA de 8 horas úteis.</div>" if t.get("type")=="incident" else ""}

<!-- DADOS DO CLIENTE -->
<div class="sec">DADOS DO CLIENTE</div>
<div class="bloco">
<table class="f">
  <tr><td class="l">Incidente / Cliente:</td><td>{t["id"]} - {t.get("requester","")}</td></tr>
  <tr><td class="l">Horário do Atendimento:</td><td>{t.get("createdAt","")}</td></tr>
  <tr><td class="l">Endereço:</td><td>{t.get("address","")} / {t.get("city","")} / {t.get("state","")}</td></tr>
  <tr><td class="l">CEP:</td><td>{t.get("cep","")}</td></tr>
  <tr><td class="l">Usuário local:</td><td>{t.get("localUser","")}</td></tr>
  <tr><td class="l">Telefone:</td><td>{t.get("phone","—")}</td></tr>
</table>
</div>

<!-- EQUIPAMENTO -->
<div class="sec">EQUIPAMENTO COM DEFEITO</div>
<div class="bloco">
<table class="f">
  <tr><td class="l">Modelo:</td><td>{t.get("equip","")} {t.get("model","")}</td></tr>
  <tr><td class="l">Numero de Serie:</td><td>{t.get("serial","—")}</td></tr>
  <tr><td class="l">Etiqueta:</td><td>{t.get("patrimony","—")}</td></tr>
  <tr><td class="l">Fabricante:</td><td>{t.get("maker","—")}</td></tr>
</table>
</div>

<!-- LAUDO -->
<div class="sec">LAUDO DO INCIDENTE</div>
<div class="bloco">
<b style="font-size:13px">TROUBLESHOOTING – TRIAGEM E DIAGNOSTICO</b>
<br><b style="font-size:12px;color:#555;margin-top:6px;display:block">INFORMAÇÕES SOBRE O CLIENTE</b>
<table class="f" style="margin-top:4px">
  <tr><td class="l">Este Cliente tem troubleshooting Voke:</td><td>{t.get("troubleshootingVoke","Sim")}</td></tr>
  <tr><td class="l">Temos acesso remoto:</td><td>{t.get("acessoRemoto","—")}</td></tr>
  <tr><td class="l">Troubleshooting elegível:</td><td>{t.get("troubleshooting","—")}</td></tr>
</table>
<br>
<b style="font-size:12px;color:#555">DEFINIÇÃO DO PROBLEMA</b>
<table class="f" style="margin-top:4px">
  <tr><td class="l" style="vertical-align:top">O que está ocorrendo:</td>
      <td style="white-space:pre-line">{t.get("desc","")}</td></tr>
  <tr><td class="l">Necessário agendar atend. presencial:</td><td>Não</td></tr>
  <tr><td class="l">Informar ao Cliente SLA de Atendimento:</td><td>{sla}</td></tr>
  <tr><td class="l">Preferência de período do dia:</td><td>Dentro do horário comercial da loja</td></tr>
  <tr><td class="l">Disponibilidade para receber:</td><td>Dentro do horário de funcionamento da loja.</td></tr>
</table>
<br>
<b style="font-size:13px">Solicito visita de técnico no local com:</b>
<table class="f" style="margin-top:6px">
  <tr><td class="l">- 1ª Opção – Peça / Equipamento:</td><td>{p1}</td></tr>
  <tr><td class="l">- 2ª Opção – Peça / Equipamento:</td><td>{p2}</td></tr>
  <tr><td class="l">- 3ª Opção – Peça / Equipamento:</td><td>{p3}</td></tr>
</table>
</div>

<!-- ITENS A LEVAR -->
<div class="sec">ITENS QUE DEVEM SER LEVADOS PARA O ATENDIMENTO</div>
<div class="bloco">
<ul>
  <li><b>BACKUP:</b>
    Opção 1: 1ª Opção – Peça / Equipamento: {b1} /
    Opção 2: 1ª Opção – Peça / Equipamento: {b2}
  </li>
  <li><b>IMAGEM:</b> N/A</li>
  <li>Ferramentas técnicas de microinformática</li>
  <li>Script: Portal de Imagens (Necessario possuir usuario e senha)</li>
  <li>Drivers do modelo solicitado</li>
  <li>Kit do técnico: Chave de fenda, Phillips, Alicate de bico, Alicate de crimpagem,
      conectores RJ45, Multímetro, Pen drive, HD externo,
      Kit de Softwares (Hiren's boot, Amidedos etc.)</li>
</ul>
</div>

{f"<div class='sec'>PARECERES TÉCNICOS</div><div class='bloco'><table class='f'>{pareceres_html}</table></div>" if pareceres_html else ""}

<!-- RODAPÉ -->
<div class="footer">
  {EMPRESA_NOME} &nbsp;|&nbsp; {EMPRESA_END}<br>
  {EMPRESA_FONE} &nbsp;|&nbsp; {EMPRESA_EMAIL}<br>
  <i>E-mail gerado automaticamente pelo sistema HelpDesk — não responda.</i>
</div>

</div></body></html>"""


def send_email(t, subject=None):
    if not subject:
        kind = "INCIDENTE" if t.get("type") == "incident" else "SOLICITAÇÃO"
        subject = f"[{kind}] {t['id']} – {t.get('equip','')} {t.get('model','')} | {t.get('requester','')}"
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = f"{EMPRESA_NOME} HelpDesk <{SMTP_USER}>"
    msg["To"]      = EMAIL_TO
    plain = (f"Chamado: {t['id']}\nTipo: {t.get('type')}\n"
             f"Cliente: {t.get('requester')}\nEquip.: {t.get('equip')} {t.get('model','')}\n"
             f"Defeito: {t.get('desc','')}\n")
    msg.attach(MIMEText(plain,    "plain", "utf-8"))
    msg.attach(MIMEText(build_html(t), "html",  "utf-8"))
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=12) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASSWORD)
            s.sendmail(SMTP_USER, [EMAIL_TO], msg.as_string())
        return True, "enviado"
    except Exception as e:
        return False, str(e)


# ══════════════════════════════════════════════════════════
#  🔌  ROTAS
# ══════════════════════════════════════════════════════════
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json() or {}
    u = USERS.get((d.get("username") or "").strip())
    if not u or u["pass"] != d.get("password",""):
        return jsonify({"ok": False}), 401
    return jsonify({"ok": True, "role": u["role"], "name": u["name"]})

@app.route("/api/tickets", methods=["GET"])
def list_tickets():
    db   = load()
    user = request.args.get("user")
    if user:
        db = [t for t in db if t.get("requesterUser") == user]
    return jsonify(db)

@app.route("/api/tickets/<tid>", methods=["GET"])
def get_ticket(tid):
    t = next((x for x in load() if x["id"] == tid), None)
    return jsonify(t) if t else (jsonify({}), 404)

@app.route("/api/tickets", methods=["POST"])
def create_ticket():
    d  = request.get_json() or {}
    t  = {
        "id":              next_id(),
        "equip":           d.get("equip",""),
        "model":           d.get("model",""),
        "serial":          d.get("serial","N/A"),
        "type":            d.get("type","request"),
        "requester":       d.get("requester",""),
        "requesterUser":   d.get("requesterUser",""),
        "phone":           d.get("phone",""),
        "maker":           d.get("maker",""),
        "patrimony":       d.get("patrimony",""),
        "address":         d.get("address",""),
        "city":            d.get("city",""),
        "state":           d.get("state","Sergipe"),
        "cep":             d.get("cep",""),
        "localUser":       d.get("localUser",""),
        "desc":            d.get("desc",""),
        "acessoRemoto":    d.get("acessoRemoto","Sim"),
        "troubleshootingVoke": d.get("troubleshootingVoke","Sim"),
        "troubleshooting": d.get("troubleshooting","SIM"),
        "pecaOp1":         d.get("pecaOp1",""),
        "pecaOp2":         d.get("pecaOp2",""),
        "pecaOp3":         d.get("pecaOp3",""),
        "backupOp1":       d.get("backupOp1",""),
        "backupOp2":       d.get("backupOp2",""),
        "fileName":        d.get("fileName",""),
        "status":          "aberto",
        "pareceres":       [],
        "avarias":         "",
        "pecas":           "",
        "equipsUtil":      "",
        "obs":             "",
        "fn":"","ft":"","nt":"",
        "createdAt":       now_str(),
        "updatedAt":       now_str(),
        "startAt":         None,
        "endAt":           None,
    }
    db = load(); db.append(t); save(db)
    ok, info = send_email(t)
    return jsonify({"ok": True, "id": t["id"], "emailStatus": info})

@app.route("/api/tickets/<tid>", methods=["PUT"])
def update_ticket(tid):
    d   = request.get_json() or {}
    db  = load()
    now = now_str()
    i   = next((i for i,x in enumerate(db) if x["id"]==tid), None)
    if i is None:
        return jsonify({"ok": False}), 404
    t = db[i]

    for f in ["equip","model","serial","maker","patrimony","type","desc","phone",
              "avarias","pecas","equipsUtil","obs","fn","ft","nt",
              "address","city","state","cep","localUser",
              "acessoRemoto","troubleshootingVoke","troubleshooting",
              "pecaOp1","pecaOp2","pecaOp3","backupOp1","backupOp2"]:
        if f in d: t[f] = d[f]
    t["updatedAt"] = now

    notify = False
    if d.get("novoParecer"):
        t.setdefault("pareceres",[]).append({
            "tech": d.get("techName","Técnico"), "at": now, "text": d["novoParecer"]})
        if not t.get("startAt"): t["startAt"] = now
        t["status"] = "atendimento"
        notify = True

    if d.get("action") == "status":
        t["status"] = d.get("newStatus", t["status"])
        if t["status"] == "atendimento" and not t.get("startAt"): t["startAt"] = now

    if d.get("action") == "conclude":
        t["status"] = "finalizado"; t["endAt"] = now
        if not t.get("startAt"):
            t["startAt"] = t["pareceres"][0]["at"] if t.get("pareceres") else t["createdAt"]
        notify = True

    db[i] = t; save(db)
    if notify:
        label = "CONCLUÍDO" if d.get("action")=="conclude" else "ATUALIZADO"
        send_email(t, subject=f"[{label}] {t['id']} – {t.get('equip','')} | {t.get('requester','')}")
    return jsonify({"ok": True, "ticket": t})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
