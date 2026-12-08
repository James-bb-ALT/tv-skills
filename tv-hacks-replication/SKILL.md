---
name: tv-hacks-replication
description: Documentar e reproduzir os procedimentos testados em LG webOS com SlopBro, Samsung TU7000 Tizen e TCL Android TV, com versões, mecanismos, evidências e rollback. Use para consultar os hacks anteriores ou replicar uma rota em aparelho autorizado.
---

# Hacks de TVs: reprodução baseada em evidências

Interaja em português brasileiro. Consolidação do laboratório Windows de Jaime em 23/11/2026; atualização 2026-12-08: root Samsung TU7020 confirmado. Carregar esta skill não conecta nem modifica TVs.

| Aparelho testado | Sistema e firmware | Acesso | Referência |
|---|---|---|---|
| LG 55QNED82ASG.AWZDLSZ | webOS 25, versão interna 10.3.2-34; 33.31.80; Linux 5.4.268-294.24.papikonda.2 aarch64 | Root via SlopBro confirmado pelo proprietário; uid 0 e persistência comprovados posteriormente | [LG/SlopBro](references/lg-slopbro.md) |
| Samsung UN58TU7020GXZD | Tizen 5.5; T-KTSU2UABC-2743.0; Linux 4.1.10 ARMv7 | Root tiz0wn confirmado (2026-12-08): one-shot Remote PC/CIFS, carrier 776 B patchado com gate de hash, boot hook uid=0, agente root sob demanda; canal de comandos via injeção SDB uid 901 | [Samsung](references/samsung-tizen.md) |
| TCL Smart TV Pro, G09_4K_GB | Android 12/API 31; AS23; STT2.230203.001 | ADB autorizado, sem exploit de root | [TCL](references/tcl-android.md) |

## Procedimento comum

1. Diferencie documentação, diagnóstico e alteração. Documentar não autoriza explorar nem reconfigurar TVs.
2. Leia a referência da plataforma. Confirme modelo, firmware, versão interna/comercial, arquitetura, UID e transporte atuais. IP histórico não é descoberta automática.
3. Compare requisitos do método e alvo. Compatibilidade de outra geração não prova compatibilidade local. Para novas versões, consulte o projeto oficial e registre data/commit.
4. Preserve backup fora da TV, estado anterior, comando, resultado e reversão. Não publique chaves SSH/ADB, credenciais SSAP, tokens HA ou access.json.
5. Execute somente o solicitado em aparelho próprio/autorizado. Preferências históricas de debloat/Alexa/Home não se transferem a outros aparelhos.
6. Valide transporte, identidade, execução/UID, readback, efeito funcional e persistência após reboot quando testada. Mensagem inicial de sucesso não prova conclusão.
7. Em timeout, consulte o estado antes de repetir. Se requisitos falharem, interrompa aquela rota; não escolha firmware, offsets ou kernel exploit de outro modelo por aproximação.
8. Entregue resultado e limites. Snapshots de RAM não comprovam ganho causal; app_disable não comprova parada de serviço; leitura shell não comprova permissões de APK.

## Evidência e dependências

Fontes históricas em `C:/Users/Jaime/Projects`. Os scripts originais podem conter IP fixo e dependências locais: leia antes de executar. Não restaure bancos inteiros nem reaplique scripts de debloat indiscriminadamente.

Use estados explícitos: confirmado em log; confirmado pelo proprietário; explicado pelo código; hipótese; falhou; não testado. Não atribua CVE sem fonte. O commit atual não comprova a revisão usada originalmente.

Leia [fontes e portabilidade](references/evidence.md) para localizar artefatos e lacunas. Esta skill documenta as rotas sem redistribuir payloads, binários ou backups pessoais.
