# TCL: ADB autorizado e limite do volume óptico

Smart TV Pro, G09_4K_GB, Android 12/API 31, AS23. Fingerprint `TCL/G09_4K_GB/G09:12/STT2.230203.001/AS23:user/release-keys`. IP histórico192.168.4.43:5555. P755 é nome do projeto, não identificação comercial conclusiva do aparelho genérico. ADB autorizado por RSA, também descoberto via mDNS; sem exploit de root.

Fontes em C:/Users/Jaime/Projects: tv-vibehack-main/README-TCL-P755.md, README-PROJECTIVY.md, backup/20261027-142837; TCL_Codex_Kit_Completo/docs/DIAGNOSTICO_TCL.md. Antes de trabalhar no kit leia AGENTS.md e seus mapas de skills/ferramentas/análise de repositórios.

```powershell
$tvIp = '<IP-ATUAL-DA-TV>'
adb connect "${tvIp}:5555"
adb -s "${tvIp}:5555" shell id
adb -s "${tvIp}:5555" shell getprop ro.build.fingerprint
adb -s "${tvIp}:5555" shell getprop ro.build.version.sdk
adb -s "${tvIp}:5555" shell getprop ro.product.model
```

Alternativa instalada na pasta tv-vibehack-main:

```powershell
$env:TV_HOST = $tvIp
& .\tools\venv\Scripts\python.exe -I .\tools\tv.py --probe
```

Helper usa adb_shell e tools/adbkey; não publicar chave. Antes de mudar algo salve inventário, enabled/disabled por usuário, Home resolvida e lista de acessibilidade. Não sobrescrever enabled_accessibility_services com lista de outra TV.

## Launcher/debloat

Google TV setup tem Home de recuperação concorrente. Historicamente foram desativados com `pm disable-user --user 0` com.google.android.apps.tv.launcherx e com.google.android.tungsten.setupwraith. Também indisponibiliza conta/setup/reparo remoto até restauração: não é bloat universal.

Launcher com.gathin.tvhome foi testado, mas estado posterior é Projectivy 4.72, versionCode 97, com.spocky.projengmenu como Home; customizado desativado. Acessibilidade original Projectivy/Button Mapper restaurada. build-and-install do customizado é rota antiga.

Desativações seletivas: ttvs, LogKit, Waterfall, e-sticker, Guard e Interactive. Obter IDs exatos em package-inventory.md/disabled-by-us.txt. ttvs agrega OTA/BI/Samba e funções auxiliares, não todos os mecanismos de atualização. Nenhum app de sistema foi desinstalado.

Padrão `pm disable-user --user 0 PACOTE`; reversão `pm enable --user 0 PACOTE`. Não copiar ledger entre TVs. Rollback na pasta do projeto:

```powershell
& .\backup\20261027-142837\restore.ps1 -TvHost $tvIp
```

Restaura Google TV pré-debloat, não Projectivy final, conservando apps já desativados anteriormente. Para mudança nova gerar baseline novo.

## Volume: prova negativa

Controle BT_RC813_M4 Consumer Control, event11; Volume+ scan 000c00e9, Volume−000c00ea. getevent -lt registrou DOWN/UP curtos/longos sem EV_KEY repeat nesses quatro testes; não determina repetição no framework.

Volume+ óptico exclusivo chegou ao Linux e não ao AccessibilityService. Com somente Bridge ativo seta para baixo chegou e volume não: conflito Projectivy/Button Mapper não explicou o resultado.

JADX 1.5.6 em JARs reais mostrou KeyboardInterceptor.getEventDelay consultando interceptKeyBeforeDispatching nas teclas 24/25; retorno negativo impede notifyKeyEvent. PhoneWindowManager com mUseTvRouting ou mHandleVolumeKeysInWM chama dispatchDirectAudioEvent e retorna -1. Consistente com observação, sem patch aplicado. InterceptApp do tcl-service.jar limita captura ao pacote foreground e limpa ao trocar app, não atende captura global demonstrada.

event11 root:input, modo 660 e uinput uhid:uhid, modo 660: shell ler não concede permissão ao APK comum. Prepare adb shell getevent -lt direcionado à TV e peça testes físicos curtos/longos Volume+/− com rota óptica registrada. Compare Linux/log do serviço. Captura, consumo e supressão OSD são provas distintas. Não declarar bridge HA/OSD concluído. Sem root, patch, keylayout ou captura exclusiva aplicados. Volume− no serviço sem teste individual equivalente registrado.

## Ferramentas/desempenho

Custom launcher: JDK 17, SDK/build-tools 34/34.0.0, minSdk 31, targetSdk 34. Projectivy: REA 6.8.0, Node 24.22.1, JADX headless 0.7.1, distinto do JADX 1.5.6 dos JARs. SHA-256 APK Projectivy: ef5b49d5735858f80d639b4851057dcbf0f7cc421cf7bbba52fb703c6efaf95d.

Compilação speed testada e revertida a speed-profile sem benefício consistente. am start reportou WARM, não cold-start controlado. Preservar animações/preferências; não alegar ganho causal FPS/RAM. JSON de PowerShell pode ser UTF-16.
