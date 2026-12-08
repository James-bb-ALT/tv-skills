# tv-skills

Skills de agente para o laboratório de TVs do Jaime.

| Skill | Cobertura |
|---|---|
| `tv-hacks-replication` | Reprodução baseada em evidências: LG webOS (SlopBro), Samsung Tizen (TU7020 — root tiz0wn confirmado em 2026-12-08), TCL Android TV |
| `webos-app-auditor` | Auditoria de apps em LG webOS |

## Uso

Cada skill é uma pasta com `SKILL.md` (frontmatter `name`/`description`) e
`references/`. Compatível com catálogos de skills de agentes (mcptoon,
`.agents/skills`, `.claude/skills`). Instalação rápida a partir de um clone:

```
mcptoon skills sync <caminho-do-clone>
```

## Estado

- **2026-12-08** — root Samsung `UN58TU7020GXZD` (`T-KTSU2UABC-2743.0`)
  confirmado via tiz0wn Remote PC/CIFS: carrier de 776 B patchado com gate de
  hash, persistência comprovada em cold boot e root sob demanda verificado de
  ponta a ponta. Detalhes e canal de comandos em
  `tv-hacks-replication/references/samsung-tizen.md`.

As skills documentam rotas sem redistribuir payloads, binários ou backups
pessoais.