# Samsung TU7020: injeção SDB e root tiz0wn

Alvo: UN58TU7020GXZD, KantSU2, T-KTSU2UABC-2743.0, Tizen 5.5, Linux 4.1.10 ARMv7, build 02/07/2026. IP histórico 192.168.4.68; SDB 26101.

Fontes em `C:/Users/Jaime/Projects/Samsung-TU7000-research`: RESULTADO.md, inspection.log, inspect_tv.py e chris-ritsen-samsung-tv-root-3b97edf/src/samsung_tv_root/sdb.py. Origem https://github.com/chris-ritsen/samsung-tv-root.

## Root tiz0wn via Remote PC/CIFS — confirmado em 2026-12-08

Segunda confirmação independente neste exato modelo/firmware, pela rota tiz0wn (matrix de cobertura do repositório `sebastianspicker/tiz0wn`, linha TU7020; issue #7).

**Rota.** Cliente Samba da TV → share SMB na LAN → `mount.smb.sh` → `bash -c "$(cat /tmp/x$$)"` → payload one-shot busca `setup.sh` + `payload.tar` do host de entrega (HTTP). Setup executa como root (`System::Privileged`). Sem exploit de kernel/USB; UEP intacto; sem mudanças de conta ou SSH.

**Persistência.** Patch de mesmo tamanho (776 B) com gate de hash no carrier `/etc/profile.d/bash_prompt_custom.sh` em `/dev/mmcblk0p19` — offset derivado somente leitura da partição viva; hash vendor `effe97f8…25e33c` (o mesmo script de 776 B da matrix pública). O gancho de boot dispara via `tizen-system-env.service`; agente root residente é baseado em arquivos (a TV não abre porta de escuta).

**Evidência.**

- Run `run-20261208T040626Z-3378`: estágios S0–S8, `block written and verified`, `OK; enable armed`.
- Cold reboot pós-patch (ciclo developer mode off/on): `boot-marker` com `uid=0` em `uptime=1`; agente self-heal; instância única via guard de pidfile.
- Fim a fim: job no agente retornou `uid=0(root) gid=0(root)`, `rc=0`.
- S6 registrou `agent did not start` (corrida de pidfile); `agent.log` prova subida e o self-heal de boot cobre. Não re-disparar o setup por essa mensagem isoladamente.

**Canal de comandos neste build (sdbd 2.2.31).** Sem shell interativo (`intershell_support:disabled`); `root on` sempre recusado (`rootonoff_support:disabled` — esperado, não é defeito); `push` funciona só em `/home/owner/share/tmp/sdk_tools`; `pull` restrito por caminho (na prática, push-only). Rota funcional:

1. `sdb push` do script → staging;
2. injeção `0 appinstall tpk new2.tpk`mv${IFS}<staged>${IFS}/tmp/x`.tpk` — executa como uid 901 (sdk), SMACK `System`, `CapEff=0`; oráculo de timing: `sleep 5` → ~10 s vs 155 ms de controle;
3. `cat${IFS}/tmp/x|bash` — o script precisa rodar via bash explícito;
4. callbacks `/dev/tcp` falham no contexto de injeção — exfiltrar via `/usr/bin/curl` POST para sink HTTP no host;
5. root: job → `/opt/usr/share/tvroot/cmd/in` (`.tmp` → `mv` `.sh`); agente responde em `cmd/out/<nome>.txt` (owner 901, 0600) com moldura `<<<TIZ0WN … start/end rc=N`.

ARG ≤150 bytes; espaços como `${IFS}`; backticks literais em aspas simples do PowerShell.

**Segurança.** Kill switch: `cmd/disabled`. Rollback acompanha o payload; último recurso: reflash USB do firmware oficial.

**Fontes.** Relatório local do run (2026-12-08) no repositório `samsung-tizen-root`; `docs/DISCLOSURE.md` e issue #7 do tiz0wn.

## Exploit e prova

Shell SDB interativo bloqueado. Caminho `0 appinstall tpk ` interpreta substituição de comando em nome de pacote. build_shell_injection codifica script em base64, injeta decodificação/execução por bash no nome .tpk e cria diretório com token para evitar duplicação. inject limita argumento a 510 bytes; use staging/capture da biblioteca para maiores. Não monte backticks manualmente em PowerShell: podem ser consumidos pelo PC.

Prova: /bin/true versus /bin/sleep2 (o comando real é `/bin/sleep 2`), delta esperado >=1,5 s, seguido de id. Resultado UID 901 SDK, SMACK System; CapEff=0 nos testes .NET. Não houve root. CVE não identificado nas fontes consultadas.

Necessário Developer Mode autorizado para o PC, SDB conectado, Python, checkout src e sdb/data/tools/sdb.exe. inspect_tv.py contém IP fixo: faça cópia configurável para outro alvo. Para a TV histórica confirmada, na pasta de pesquisa:

```powershell
python .\inspect_tv.py 'id'
python .\inspect_tv.py 'uname -a'
```

Para prova inicial use connect(), require_device() e require_shell_injection() de SdbClient antes de capture('id'). Helper registra inspection.log. Confira saída real e [exit:0]; erro do instalador isolado não prova resultado da execução. SMACK System não significa root.

## Anúncios

ads_config.py lê JSON via `buxton2ctl get system db/adagent/config_status`, preserva outros campos e define AppsAdStatus, EdenImmersiveAdStatus e EpgAdStatus como off. Salva original uma vez em ads-config-original.json e faz readback. Usuário confirmou que propaganda sumiu; persistência após reboot/atualização remota não demonstrada.

```powershell
python .\ads_config.py verify
python .\ads_config.py apply
python .\ads_config.py restore
```

Alternativas, não sequência para executar inteira. Confira pedido de mudança, IP e baseline. verify salva cópia local sem alterar essa configuração da TV.

## Retomada Stremio

MultitaskConfig.cs/DLL chamou fconfig_set_bool para `com.samsung/featureconf/multitasking_support=true` por dotnet-launcher --standalone. Retorno 0 e leituras fconfig/system_info confirmaram 1. Elegibilidade Stremio passou a supported=1. Usuário confirmou retomada por toque curto em standby. Cold reboot e todos os apps não demonstrados.

```powershell
python .\multitask_config.py query
python .\multitask_config.py enable
python .\multitask_config.py restore
```

Depende da DLL e arquivos em /home/owner/share/tmp/sdk_tools/. Revisar staging original, ABI, fonte e multitask-original.json antes de portar. query também usa arquivos temporários. enable-cold não pertence à receita confirmada de standby.

## Falhas e limites

- /usr/bin/dotnet ausente bloqueou archive-root; dotnet-launcher não implica root.
- dotnet-inhouse recusado por privilégio; certificado SDK de plataforma recusado; import libc bloqueado por DotnetPolicyChecker.
- ps_mount/ps_mount_cifs têm ExecStart=/bin/true; montagem privilegiada esperada por outros projetos indisponível.
- Home em .app-context.db é root:root. Troca db/first_screen/type não redirecionou Home; original restaurado. Não copiar bancos inteiros de volta.
- Forçar chaves de boot do Stremio falhou: tvctx-manager regravou valores no desligamento. Solução validada foi multitasking_support.
- pkgcmd -D marcou quatro apps de telemetria desativados após reboot, mas processos voltaram via systemd. Não comprova parada efetiva.
- Registros TV Plus desativados não impediram abertura pelo middleware.
- Free My TV 1.3.0 instalado e depois removido. Home substituta/início automático sem solução validada.
- Rotas USB/kernel de outros modelos pesquisadas, não aplicadas; compatibilidade KantSU2 não demonstrada.

Rollback adicional: restore_telemetry.py usa telemetry-baseline.json; stremio_boot.py restore desfaz o experimento correspondente. Ler RESULTADO.md e conferir IP/backups antes.
