# Fontes e portabilidade

Consolidação 23/11/2026, America/Sao_Paulo. Nenhum teste novo ou alteração nas TVs durante criação. Scripts históricos lidos, não reaplicados.

Logs/readbacks e testes físicos estabelecem resultados específicos. Proprietário confirmou SlopBro na LG. Código/README explica mecanismo e receita, não comprova invocação original. Pesquisa de outros modelos não demonstra compatibilidade.

Raiz C:/Users/Jaime/Projects:

- slopbro: README.md, slopbro.py, wwwroot/index.html, main.js, autoroot.sh (AGPLv3+; payload mantido no repositório original).
- LG-Glasshouse-20261118: RELATORIO.md, RESTORE.md, before/after, backups/scripts.
- LG-CleanYourTV-20261121: RELATORIO.txt, STREAMING-ALEXA.txt, DEVMODE-VOICE-REMOVAL.txt, RESTORE.txt, IPK1.6.30/sha256.
- Samsung-TU7000-research: RESULTADO.md, inspection.log, ads_config.py, multitask_config.py, MultitaskConfig.cs e checkout arquivado.
- tv-vibehack-main: READMEs TCL/Projectivy, backup; TCL_Codex_Kit_Completo: DIAGNOSTICO_TCL.md e AGENTS/mapas.

Preservar fontes brutas; algumas têm mojibake. Não deduzir resultados de trechos truncados. source-manifest.json registra tamanho/SHA-256 de fontes selecionadas, não autentica terceiros nem prova execução.

Para portar obter repositórios/revisões e artefatos por canal privado. Skill não embute payloads, APKs, DLLs, IPKs, chaves ou backups. Identificar dependência ausente antes de prometer execução.

Lacunas: comando/commit exatos do SlopBro original não recuperados; sem matriz universal de firmwares ou CVE identificado; considerar aviso de correção SlopBro em webOS10/11. Samsung sem root, sem prova de persistência ads/cold reboot. TCL sem captura/supressão global de volume óptico por app comum validada.
