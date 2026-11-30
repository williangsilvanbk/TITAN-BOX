# 🌳 IpêBox — CMDB

Sistema de inventário de infraestrutura (CMDB) inspirado no NetBox, construído com Python, NiceGUI e SQLModel.

## ✨ Stack

- **Backend/UI:** [NiceGUI](https://nicegui.io/) 4.x (FastAPI + Vue/Quasar)
- **ORM:** [SQLModel](https://sqlmodel.tiangolo.com/) (SQLAlchemy + Pydantic)
- **Banco:** SQLite (arquivo local em `data/ipebox.db`)
- **Mapa:** [vis-network](https://visjs.github.io/vis-network/) via CDN

## 🚀 Como rodar

```bash
git clone git@github.com:williangsilvanbk/TITAN-BOX.git
cd TITAN-BOX

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m app.main
Abra em: http://localhost:8080

📂 Estrutura
text
ipebox/
├── app/
│   ├── main.py            # entrypoint NiceGUI
│   ├── database.py        # engine + sessão SQLModel
│   ├── seed.py            # dados de exemplo
│   ├── models/            # Region, Site, Device, Interface, Cable, IPAM
│   └── ui/                # layout, dashboard, devices, map
├── data/                  # SQLite (não versionado)
├── requirements.txt
└── README.md
📍 Roadmap
☑ Fase 1 — Fundação (NiceGUI + SQLModel + tema Ipê)
☑ Fase 2 — Modelos completos + relacionamentos + seed
□ Fase 3 — CRUD completo, detalhes do dispositivo, filtros
□ Fase 4 — IPAM interativo
□ Fase 5 — Autenticação
□ Fase 6 — Auditoria
text

Salve.

---

## 📝 Passo 3 — Inicializar o repositório Git

```bash
cd ~/ipebox
git init
git branch -M main
Se o git init reclamar de identidade não configurada:

bash
git config --global user.name "Willian Silva"
git config --global user.email "seu-email@exemplo.com"
⚠️ Use o e-mail associado à sua conta do GitHub para os commits serem atribuídos a você.

📝 Passo 4 — Verificar o que será versionado
Antes do primeiro commit, confira exatamente o que entrará:

bash
git status
Saída esperada (resumida):

text
Untracked files:
  .gitignore
  README.md
  app/
  requirements.txt
⚠️ Não deve aparecer .venv/, data/ipebox.db ou __pycache__/. Se aparecer algo desses, seu .gitignore está errado — me avise.

📝 Passo 5 — Primeiro commit
bash
git add .
git commit -m "feat: fundação do IpêBox (CMDB) — fases 1 e 2

- Estrutura NiceGUI + SQLModel + SQLite
- Modelos: Region, Site, Location, Rack, Manufacturer, DeviceType,
  Device, Interface, Cable, VRF, Prefix, IPAddress
- Seed com topologia de exemplo (12 devices, 9 cabos)
- UI: layout tema Ipê, dashboard, dispositivos, mapa interativo (vis-network)"
📝 Passo 6 — Linkar o repositório remoto
bash
git remote add origin git@github.com:williangsilvanbk/TITAN-BOX.git
