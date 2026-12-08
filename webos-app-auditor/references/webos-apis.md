# Referências e cautelas técnicas — webOS TV

## Inventário (somente leitura)

Exemplos iniciais; confirmar nomes disponíveis no firmware real:

```sh
luna-send -n 1 -f 'luna://com.webos.applicationManager/listApps' '{}'
luna-send -n 1 -f 'luna://com.webos.applicationManager/listLaunchPoints' '{}'
```

Variantes em webOS OSE podem usar `com.webos.service.applicationmanager`, mas a TV de consumo não é necessariamente idêntica ao OSE. `listLaunchPoints` lista ícones/pontos de inicialização, não todos os componentes. Examine apps de sistema somente leitura sem assumir que cada pasta corresponde a app em execução.

- Referência webOS Homebrew (LS2): https://www.webosbrew.org/pages/luna-service-bus.html
- Guia oficial `luna-send`: https://www.webosose.org/docs/tools/commands/luna-send/
- Gerenciador oficial: https://www.webosose.org/docs/reference/ls2-api/com-webos-service-applicationmanager/

## Remoção de apps removíveis

A API oficial do webOS OSE possui `com.webos.appInstallService/remove` e `dev/remove` para apps apropriados. A documentação distingue instalação regular de instalação em modo desenvolvedor, e um sucesso inicial não prova o término da operação. **Antes de usar, confirmar a compatibilidade no firmware webOS TV**; não presumir que a API do OSE tenha as mesmas restrições e autorizações.

- https://www.webosose.org/docs/reference/ls2-api/com-webos-appinstallservice/

## Apps da LG embutidos

Ocultar apps nativos é normalmente mais seguro que apagar seus arquivos. Projetos da comunidade usam listas de aplicativos bloqueados da LG para esconder apps sem alterar partição de sistema. **Os caminhos e a persistência mudam entre gerações do webOS**: detectar mecanismo e testar reversibilidade antes de qualquer escrita.

- https://github.com/Ninelpienel/slopOS
- https://github.com/Reveal80/lg-webos-debloat
- https://github.com/rorygallagher2024/glasshouse

Importante: métodos de reinicialização de `sam` podem deixar a tela preta em certas TVs; preferir reboot normal se realmente necessário e se aprovado.

## Proteções mínimas

Nunca excluir fisicamente apps em pastas de sistema ou desligar serviços ligados a recuperação, renderização de tela, HDMI, DRM, rede, controle, root/SSH, Homebrew Channel e Glasshouse sem investigação aprofundada específica e consentimento separado. Não confundir desinstalar (perda possível de dados), ocultar, impedir preload, desabilitar processo e bloquear domínio DNS.
