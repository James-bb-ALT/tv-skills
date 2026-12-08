# LG webOS: SlopBro e ambiente posterior

## Alvo e proveniência

- LG 55QNED82ASG.AWZDLSZ, firmware 33.31.80, webOS comercial 25.
- Versão interna 10.3.2, release 10.3.2-34 (ponytail-papikonda).
- Linux 5.4.268-294.24.papikonda.2, aarch64, kernel compilado em 19/01/2026. Data do kernel não equivale à data do firmware.
- Proprietário confirmou em 23/11/2026 que o exploit utilizado foi **SlopBro**. Logs posteriores comprovam root/persistência; transcript completo e comando exato da exploração inicial não foram recuperados.
- Checkout consultado: `C:/Users/Jaime/Projects/slopbro`, origin https://github.com/throwaway96/slopbro, HEAD `f76b717c7e7b537158bca9969a2675f847019c51`, sem alterações reportadas pelo git. Essa revisão não é necessariamente a executada originalmente.

O README local anuncia uso bem-sucedido em webOS 4–11, mas **avisa que SlopBro não é esperado funcionar em webOS 10/11 com firmware lançado desde aproximadamente 10/10/2026**, quando LG corrigiu efetivamente jsserver. Não converter isso em faixa numérica universal de firmware. O caso local é confirmado pelo proprietário, não prova para todo modelo/região com 33.31.80. A recomendação upstream de dejavuln-autoroot em webOS 3.5/4.x não significa que ele foi usado aqui. CVE não identificado nas fontes consultadas.

## Cadeia de exploração

1. `slopbro.py` inicia HTTP no computador, conecta por SSAP à TV e solicita pareamento na tela. Credencial fica em `.key`.
2. Seleciona aplicação WAM compatível e abre nela `wwwroot/index.html`. Certos contextos WAM permitem Luna privilegiado; abrir o HTML em navegador comum não equivale a esse contexto.
3. A página usa `luna://com.webos.service.downloadmanager/download` para baixar arquivos do pacote falso e shell script em `/media/internal/downloads`, aguardando eventos finais de conclusão.
4. Solicita `luna://com.webos.service.jsserver/run`. O pacote imita `com.webos.service.jsserver`; o lançamento vulnerável permite executar seu `main.js` como root. Consulte `runService` em index.html para argumentos exatos da revisão.
5. `fake-service-path`, padrão `/usr/palm/services/com.palm.service.devmode`, contorna a primeira tentativa de correção do lançamento. Não é um bypass garantido da correção definitiva.
6. `main.js` chama `/bin/sh` com `autoroot.sh` por `child_process.execFileSync` e registra `/tmp/slopbro.log`.
7. `autoroot.sh` verifica UID, instala Homebrew Channel e habilita persistência. Neste checkout o download aponta para **Homebrew Channel 0.7.3**; não é uma versão do SlopBro nem prova da versão instalada originalmente.

Não há evidência de exploit de kernel nessa rota. A cadeia atravessa o contexto privilegiado WAM/Luna e execução de serviço jsserver.

## Preparação

Python 3.8+, checkout completo com wwwroot, TV ligada e autorização do proprietário para root. Rede deve permitir PC→TV e TV→PC. SSAP utiliza portas 3001/3000 conforme a negociação do script. HTTP prefere 8080 e pode escolher outra porta se ocupada: use a URL impressa. Verifique firewall Windows, isolamento de clientes, VPN e IP LAN selecionado antes de concluir incompatibilidade.

No PowerShell, substitua os IPs pelos atuais:

```powershell
Set-Location C:/Users/Jaime/Projects/slopbro
$tvIp = '<IP-ATUAL-DA-TV>'
$pcIp = '<IP-LAN-DO-PC>'
python .\slopbro.py --help
python .\slopbro.py --local-ip $pcIp --test-server simple $tvIp
```

Abra na TV a URL impressa. Esse modo testa HTTP sem parear nem lançar o exploit. Encerre com Ctrl+C antes da execução real. Quando root estiver solicitado:

```powershell
python .\slopbro.py --debug --local-ip $pcIp --webos-version 10 $tvIp
```

Aceite o pareamento na TV e acompanhe tela/logs. **10** é a versão interna correspondente a webOS 25 deste aparelho. O launcher não autodetecta essa versão. O comando é uma receita derivada do checkout, não uma transcrição da invocação histórica.

Opções relevantes:

- `--debug`: mais informações em tela/autoroot.log.
- `--local-ip`: evita escolha incorreta da interface do PC.
- `--fake-service-path`: caminho do contorno inicial; preserve o padrão salvo evidência específica.
- `--no-fake-service-path`: desliga o contorno; não corrige genericamente firmware novo.
- `--asset-source auto|dir|embedded`: seleciona arquivos; auto prefere assets embutidos quando presentes. Para o checkout normal, confirme wwwroot e versão dos arquivos.
- `--curl-insecure`: desliga verificação TLS do download; não usar por padrão. Primeiro corrija relógio, certificados e conectividade.
- `--test-server payload`: serve o exploit real; não tratar como teste simples de conectividade.

Para empacotar o launcher em arquivo único, a ferramenta `tools/package_single_file.py` exige Python 3.12+, distinto do runtime 3.8+. Não é necessário empacotar para executar o checkout.

## Diagnóstico e prova de sucesso

Separe falhas: pareamento; aplicação WAM ausente/incorreta; URL inacessível; download incompleto; negação Luna/jsserver; autoroot/instalação; persistência. Colete logs antes de repetir. Não reaplique exploit em TV já com root apenas para instalar launcher.

Depois de obter acesso pelo transporte realmente disponível, consulte `id`, `uname -a`, `cat /etc/os-release` e modelo/firmware pela API/tela real. Verifique Homebrew e persistência após reboot autorizado. Guarde `/tmp/slopbro.log` e autoroot.log no caminho informado pelo payload antes de reiniciar; /tmp pode ser volátil.

Neste caso Telnet root sem senha estava inicialmente disponível. Foi substituído por SSH Dropbear com chave Ed25519 em `%USERPROFILE%/.ssh/lg_glasshouse`. UID 0 e conexão após reboot foram verificados; Telnet 23 foi desligado. Não copiar a chave para a skill nem expor portas na internet.

O Developer Mode oficial usava prisoner/9922. Seu script de expiração pode apagar /media/developer; foi primeiro desativado com backup, depois o app foi removido. Não reativar automaticamente nem apagar `/var/lib/webosbrew/startup.sh` ou marcador `devmode_enabled`. Não aplicar downgrade/flash como tentativa automática de contornar correção.

## Pós-root: ferramentas e versões

**Glasshouse 0.156.0+b4718598**, instalação por server/deploy.sh do commit b4718598. Gerenciou consentimentos, ACR/Live Plus, promoções, hosts ads/telemetry e serviços opcionais. Dashboard 127.0.0.1:8080 via SSH. Kernel sem ip_tables: não presumir imposição de firewall. Fonte `LG-Glasshouse-20261118/RELATORIO.md`, RESTORE.md e before/after. SSH e Telnet são transportes; Glasshouse não foi o exploit de root.

**CleanYourTV manager 1.6.30, launcher 1.5.24**. IPK local com SHA-256 conferido; instalador revisado `LG-CleanYourTV-20261121/install-reviewed.sh`. O wrapper install-manager.py executa na TV `CYTV_IPK=/tmp/cytv-reviewed.ipk sh /tmp/cytv-reviewed-install.sh`, depois da transferência. Confirme identidade e ambos os arquivos antes de usar. Instalador reconheceu Home Flutter sem --force, embora firmware exato não constasse da lista. Montagem Home persistiu em reboot. Zram 512 MB, LZ4, prioridade 10, vm.page-cluster 0 e TRIM semanal verificados. CleanYourTV é pós-root, não exploração.

Estado posterior substitui relatórios iniciais:

- `STREAMING-ALEXA.txt`: residentes Stremio/Disney+/YouTube; preload desligado Prime/Globoplay/Netflix. Stremio/Disney usam hook de lançamento limitado, não daemon eterno nem garantia de residência sob pressão de RAM.
- Alexa foi removida logicamente por pedido explícito posterior. blockedServices sozinho falhou; houve lista de apps bloqueados e stubs reversíveis em RAM no adapter. Hook testado no boot corrente, sem reboot adicional posterior registrado.
- `DEVMODE-VOICE-REMOVAL.txt`: Developer Mode e módulo de voz local adicional removidos. LG voice não foi desligada. Root e SSH foram verificados após remoção, sem reboot extra.

Essas escolhas não são pré-requisitos do SlopBro nem preferências universais.

## Rollback

- Glasshouse: leia `LG-Glasshouse-20261118/RESTORE.md`; `python rollback.py` preserva SSH/root e Developer Mode desativado. `--restore-consents` também reaceita acordos; não incluir por padrão.
- CleanYourTV: leia `LG-CleanYourTV-20261121/RESTORE.txt`; `python restore-previous.py` volta ao Home LG e desfaz otimizações próprias. Desinstalação oficial reinicia TV.
- Streaming/Alexa: `python restore-streaming-selection.py` após revisão de código/backups.
- Esses rollbacks não são unroot nem imagem de fábrica. Não prometer reversão do exploit sem procedimento específico verificado. Não extrair backups indiscriminadamente sobre o sistema.

Home/root tiveram teste em reboot. Usuário confirmou reprodução/HDMI/Alexa antes dos ajustes posteriores da Alexa; não transferir essa confirmação ao estado posterior. Snapshots de RAM não comprovam ganho de desempenho permanente.
