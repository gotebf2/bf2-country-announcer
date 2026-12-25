# bf2-country-announcer

Script para servidores de **Battlefield 2** que anuncia no chat o país de cada jogador que entra. Cada pessoa recebe o aviso no idioma do próprio país.

| Quem lê | O que aparece |
|---|---|
| Brasil, Portugal... | `Player [ Fulano ] entrou no servidor. Pais: [ Brasil ]` |
| Argentina, Espanha, México... | `Jugador [ Fulano ] entro en el servidor. Pais: [ Brasil ]` |
| Outros países | `Player [ Fulano ] joined the server. Country: [ Brazil ]` |

## Como funciona

- O aviso sai no **primeiro respawn** do jogador, quando ele já está vendo o chat.
- O país vem do IP, consultado em um banco local. O servidor não acessa a internet para isso.
- Se o país for desconhecido, o aviso sai sem ele.
- Só o país aparece no chat, nunca o IP.

## Requisitos

- Servidor dedicado de Battlefield 2. Testado na versão 1.5 (Linux).
- Um banco `GeoIP.dat` de **países, IPv4, no formato antigo (legacy)**, baixado à parte. O formato `.mmdb` não funciona.

## Onde ficam os arquivos

Todos vão para a **mesma pasta** do servidor:

```
bf2/mods/bf2/python/game/
```

`bf2/` é a pasta principal do servidor, onde fica o executável. O nome dela pode ser outro na sua instalação. No final, deve ficar assim:

```
bf2/
└── mods/
    └── bf2/
        └── python/
            └── game/
                ├── __init__.py   carrega o script
                ├── pais.py       monta e envia o aviso
                ├── geoip.py      descobre o país pelo IP
                └── GeoIP.dat     banco de países (baixado à parte)
```

## Instalação

1. Copie `pais.py` e `geoip.py` para `bf2/mods/bf2/python/game/`.

2. Baixe o banco de países em um destes sites:
   - [Miyuru](https://miyuru.lk/geoiplegacy): arquivo [maxmind4.dat.gz](https://dl.miyuru.lk/geoip/maxmind/country/maxmind4.dat.gz)
   - [Mailfud](https://mailfud.org/geoip-legacy/): arquivo [GeoIP.dat.gz](https://mailfud.org/geoip-legacy/GeoIP.dat.gz)

3. Extraia o `.gz`, renomeie para `GeoIP.dat` e coloque em `bf2/mods/bf2/python/game/`.

4. Abra o `bf2/mods/bf2/python/game/__init__.py` do servidor e acrescente no final:

   ```python
   import pais
   pais.init()
   ```

   **Não substitua o `__init__.py` se ele já carregar outros scripts**, ou eles deixarão de funcionar. O arquivo deste repositório contém só essas duas linhas e serve para servidores sem outros scripts. Exemplo com um script que já existia:

   ```python
   import outro_script
   outro_script.init()

   import pais
   pais.init()
   ```

5. Reinicie o servidor. No console deve aparecer `pais.py carregado`.

> No Linux, maiúsculas e minúsculas fazem diferença: `geoip.py` é o código e `GeoIP.dat` é o banco. Os dois são necessários.

### Opcional: proteger o servidor contra erros

Se faltar algum arquivo, o servidor não sobe. Para que ele suba mesmo assim, apenas sem o aviso, use este bloco no lugar das duas linhas, com tab no recuo:

```python
import host

try:
	import pais
	pais.init()
except Exception, e:
	host.rcon_invoke('echo "pais.py falhou: %s"' % str(e).replace('"', "'"))
```

## Atualizar o banco de países

Os IPs mudam de país com o tempo, então atualize o banco de vez em quando: repita os passos 2 e 3 da instalação, substituindo o `GeoIP.dat` antigo, e reinicie o servidor.

## Configuração

Tudo fica no topo do `pais.py`. Escreva sem acentos e reinicie o servidor depois de mudar.

| Opção | Para que serve |
|---|---|
| `CAMINHO_BANCO` | Onde está o `GeoIP.dat`. O padrão é relativo à pasta principal do servidor; se não funcionar, use o caminho completo |
| `LETRA_GRANDE` | `1` para letra grande, `0` para normal |
| `IDIOMA_PADRAO` | Idioma de quem não está em `IDIOMAS` |
| `IDIOMAS` | Quais países usam cada idioma |
| `MENSAGEM` | Texto do aviso em cada idioma |
| `MENSAGEM_SEM_PAIS` | Texto usado quando o país é desconhecido |
| `TRADUCAO` | Nomes dos países em cada idioma |

Nos textos, `NOME` e `PAIS` são trocados pelos dados do jogador, e o que estiver entre `*asteriscos*` sai em laranja.

Para acrescentar um idioma, inclua o código dele em `IDIOMAS`, `MENSAGEM` e `MENSAGEM_SEM_PAIS`. Em `TRADUCAO` é opcional: o que faltar aparece em inglês.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `No module named pais` ou `geoip` | O arquivo não está em `bf2/mods/bf2/python/game/`, tem outro nome ou está sem permissão de leitura |
| `nao foi possivel abrir ...` | Confira o `CAMINHO_BANCO` e o nome do `GeoIP.dat` |
| Aviso sem o país | O banco não conhece o IP (normal em rede local) ou está desatualizado |
| País errado | O jogador pode estar usando VPN |

## Créditos

- `geoip.py`: jat gotamaro, 2008 (`jatcore.py` no original), incluído sem alterações.
- Bancos de países: convertidos por [Miyuru Sankalpa](https://miyuru.lk/geoiplegacy) e pelo [Mailfud](https://mailfud.org/geoip-legacy/) a partir dos dados GeoLite2, da [MaxMind](https://www.maxmind.com). Não são distribuídos aqui; consulte as licenças nos sites de origem.
