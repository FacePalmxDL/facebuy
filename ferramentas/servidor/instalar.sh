#!/usr/bin/env bash
# FaceBuy-Site no servidor (Linux): instala ou atualiza. Idempotente.
# NÃO cria crons, NÃO publica, NÃO manda mensagem no Telegram.
# Uso: bash instalar.sh [facebuy-estado.tgz]
#   facebuy-estado.tgz = arquivos fora do Git vindos do PC (CONTINUIDADE.md, rascunhos, estado do robô).
set -euo pipefail

DEST="${FACEBUY_DIR:-$HOME/facebuy-site}"
REPO="${FACEBUY_REPO:-FacePalmxDL/facebuy}"
REPO_HTTPS="https://github.com/$REPO.git"
REPO_SSH="git@github.com:$REPO.git"
CHAVE="$HOME/.ssh/facebuy_deploy"
HOSTS="$HOME/.ssh/known_hosts_github"
ESTADO_TGZ="${1:-}"
[ -n "$ESTADO_TGZ" ] && ESTADO_TGZ="$(readlink -f "$ESTADO_TGZ")"

for c in git python3 ssh ssh-keygen curl; do
  command -v "$c" >/dev/null || { echo "ERRO: falta o comando $c"; exit 1; }
done
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || { echo "ERRO: precisa de Python 3.10+"; exit 1; }

# 1) Chave de envio só deste repositório (deploy key), gerada aqui. A privada nunca sai do servidor.
install -d -m 700 "$HOME/.ssh"
[ -f "$CHAVE" ] || ssh-keygen -q -t ed25519 -N '' -C "facebuy-deploy@$(hostname)" -f "$CHAVE"
chmod 600 "$CHAVE"

# 2) Chaves do github.com pela API oficial (HTTPS), em vez de aceitar no escuro.
curl -fsS https://api.github.com/meta \
  | python3 -c 'import json,sys; [print("github.com", k) for k in json.load(sys.stdin)["ssh_keys"]]' > "$HOSTS.tmp"
if [ -s "$HOSTS.tmp" ]; then mv "$HOSTS.tmp" "$HOSTS"; chmod 644 "$HOSTS"; else rm -f "$HOSTS.tmp"; echo "ERRO: não li as chaves do GitHub"; exit 1; fi

# 3) Código: envio pelo SSH com a chave acima. Busca pelo HTTPS público ou, com o repositório privado, pelo mesmo SSH.
SSH="ssh -i $CHAVE -o IdentitiesOnly=yes -o UserKnownHostsFile=$HOSTS -o StrictHostKeyChecking=yes"
BUSCA="$REPO_HTTPS"
if ! GIT_TERMINAL_PROMPT=0 git ls-remote -q "$REPO_HTTPS" >/dev/null 2>&1; then
  BUSCA="$REPO_SSH"
  # Servidor novo e repositório privado: a chave precisa estar no GitHub antes de baixar o código.
  if ! erro=$(GIT_SSH_COMMAND="$SSH" git ls-remote -q "$REPO_SSH" 2>&1 >/dev/null); then
    echo "$erro"
    echo "Se faltou acesso, cadastre esta chave no GitHub, em $REPO > Settings > Deploy keys, com escrita, e rode de novo:"
    cat "$CHAVE.pub"
    exit 1
  fi
fi
[ -d "$DEST/.git" ] || GIT_SSH_COMMAND="$SSH" git clone -q "$BUSCA" "$DEST"
cd "$DEST"
git remote set-url origin "$BUSCA"
git remote set-url --push origin "$REPO_SSH"
git config core.sshCommand "$SSH"
git config user.name "FacePalmxDL"
git config user.email "326619354+FacePalmxDL@users.noreply.github.com"
git fetch -q origin
git checkout -q main
git pull -q --rebase --autostash origin main

# 4) publicar/ = worktree do ramo gh-pages (o gerar.py publica por ele).
if [ ! -e publicar/.git ]; then
  git worktree prune
  rm -rf -- "$DEST/publicar"
  git worktree add -q publicar gh-pages
fi

# 5) Ajustes desta máquina (fora do Git): avisos pelo Bot API direto, resposta cai no Hermes do servidor.
[ -f local.json ] || printf '{\n  "telegram": "direto"\n}\n' > local.json

# 6) Estado que não vai para o Git (só os caminhos esperados).
if [ -n "$ESTADO_TGZ" ]; then
  python3 - "$ESTADO_TGZ" <<'PY'
import sys, tarfile
ok = ("CONTINUIDADE.md", "ferramentas/estado-produtos.json")
pastas = ("conteudo/rascunhos/", "conteudo/descartados/")
with tarfile.open(sys.argv[1]) as t:
    ms = [m for m in t.getmembers() if m.isfile() and (m.name in ok or m.name.startswith(pastas))]
    t.extractall(".", members=ms, filter="data")
    print("estado importado:", ", ".join(m.name for m in ms) or "nada")
PY
fi

# 7) Script do cron sem IA (conferência semanal dos produtos).
install -d "$HOME/.hermes/scripts"
install -m 644 ferramentas/servidor/facebuy_site_produtos.py "$HOME/.hermes/scripts/facebuy_site_produtos.py"

# 8) Diagnóstico (não publica nem manda mensagem) e chave pública para cadastrar no GitHub.
python3 gerar.py diagnostico
echo
echo "CHAVE PUBLICA (deploy key com escrita em $REPO):"
cat "$CHAVE.pub"
