# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.0.0-rc1] - 2025-07-01

Primeira versão candidata à publicação.

### Funcionalidades

- Conversão de PDF, DOCX, ODT, TXT e HTML para Markdown
- Anonimização de CPF, CNPJ, e-mail, telefone e processo CNJ
- Geração de YAML com mapeamento das substituições
- Processamento individual, em lote e por pasta
- Interface desktop com PySide6 e tema nativo Qt/KDE
- Drag & Drop para arrastar arquivos e pastas
- Cópia de Markdown e Markdown anonimizado para área de transferência
- Abertura direta da pasta de saída
- Barra de status com progresso e informações do sistema
- Painel lateral com estatísticas, fila de processamento e detalhes
- Persistência de configurações (opções e pasta de saída)
- Janela Sobre com informações do aplicativo
- Design system reutilizável com componentes padronizados

### Empacotamento

- Estrutura de packaging para Windows (PyInstaller)
- Estrutura de packaging para Flatpak
- Atalho .desktop para Linux
- Scripts de instalação e desinstalação
- Constantes de versão centralizadas em app_info.py

### Documentação

- README completo com instalação, estrutura e contribuição
- CHANGELOG seguindo Keep a Changelog
- Metainfo AppStream para Flatpak
