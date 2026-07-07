# RECOVERY

## Visão Geral

Este documento define procedimentos de recuperação para o projeto EraserID.

## Cenários de Recuperação

### 1. Código Fonte Corrompido

#### Procedimento
1. Verificar histórico Git: `git log --oneline`
2. Identificar último commit estável
3. Restaurar: `git checkout <commit-hash> -- <arquivo>`
4. Ou reverter: `git revert HEAD`

#### Comandos
```bash
# Ver alterações
git status
git diff

# Reverter último commit
git revert HEAD

# Restaurar arquivo específico
git checkout HEAD -- <arquivo>
```

### 2. Dependências Quebradas

#### Procedimento
1. Verificar requirements.txt
2. Recriar virtualenv: `python -m venv .venv`
3. Reinstalar: `pip install -r requirements.txt`

### 3. Build Windows Falhou

#### Procedimento
1. Verificar log do GitHub Actions
2. Verificar versão do PyInstaller
3. Rebuild manual: `pyinstaller packaging/windows/eraserid.spec`

---

## Contatos

| Papel | Contato |
|-------|---------|
| Desenvolvedor | VanglDev |
| Repositório | https://github.com/vangldev/EraserID |

---

**Última atualização:** 2026-07-07
