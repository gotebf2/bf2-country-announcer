# pais.py - anuncia no chat o pais de cada jogador, no primeiro respawn dele
# Cada jogador recebe o aviso no idioma do pais dele (pelo IP).
# Requer: geoip.py e GeoIP.dat
#
# Em python/game/__init__.py:
#     import pais
#     pais.init()

import host
import bf2.PlayerManager
import game.geoip

# --- Configuracao ---
CAMINHO_BANCO = 'mods/bf2/python/game/GeoIP.dat'

# 1 = letra grande, 0 = letra normal
LETRA_GRANDE = 1

# Idioma de quem nao estiver na lista IDIOMAS
IDIOMA_PADRAO = 'en'

# Paises (codigo de 2 letras) que usam cada idioma
IDIOMAS = {
	'pt': ['BR', 'PT', 'AO', 'MZ', 'CV', 'GW', 'ST'],
	'es': ['ES', 'MX', 'AR', 'CO', 'CL', 'PE', 'VE', 'UY', 'PY', 'BO', 'EC',
	       'CR', 'PA', 'CU', 'DO', 'GT', 'HN', 'NI', 'SV', 'PR', 'GQ'],
}

# Textos por idioma, sem acentos. O que estiver entre *asteriscos* sai em laranja.
# NOME e PAIS (em maiusculas) sao trocados pelos dados do jogador.
MENSAGEM = {
	'pt': '   *Player [* NOME *] entrou no servidor. Pais: [* PAIS *]*',
	'es': '   *Jugador [* NOME *] entro en el servidor. Pais: [* PAIS *]*',
	'en': '   *Player [* NOME *] joined the server. Country: [* PAIS *]*',
}
MENSAGEM_SEM_PAIS = {
	'pt': '   *Player [* NOME *] entrou no servidor.*',
	'es': '   *Jugador [* NOME *] entro en el servidor.*',
	'en': '   *Player [* NOME *] joined the server.*',
}

# O banco traz os nomes em ingles. Pais que nao estiver aqui aparece em ingles.
TRADUCAO = {
	'pt': {
		'Brazil': 'Brasil',
		'United States': 'Estados Unidos',
		'United Kingdom': 'Reino Unido',
		'Germany': 'Alemanha',
		'France': 'Franca',
		'Spain': 'Espanha',
		'Italy': 'Italia',
		'Netherlands': 'Holanda',
		'Russian Federation': 'Russia',
		'Japan': 'Japao',
		'Uruguay': 'Uruguai',
		'Paraguay': 'Paraguai',
	},
	'es': {
		'Brazil': 'Brasil',
		'United States': 'Estados Unidos',
		'United Kingdom': 'Reino Unido',
		'Germany': 'Alemania',
		'France': 'Francia',
		'Spain': 'Espana',
		'Italy': 'Italia',
		'Netherlands': 'Paises Bajos',
		'Russian Federation': 'Rusia',
		'Japan': 'Japon',
	},
	'en': {
		'Russian Federation': 'Russia',
	},
}

# Codigos de formatacao do chat do BF2 (\xa7 e o simbolo de paragrafo)
COR = '\xa7C1001'
GRANDE = '\xa73'

geo = None

# Jogadores que conectaram e ainda nao deram o primeiro respawn
aguardando = {}

def init():
	global geo

	try:
		geo = game.geoip.init(CAMINHO_BANCO)
	except:
		host.rcon_invoke('echo "pais.py: nao foi possivel abrir %s"' % CAMINHO_BANCO)
		return

	host.registerHandler('PlayerConnect', onPlayerConnect, 1)
	host.registerHandler('PlayerDisconnect', onPlayerDisconnect, 1)
	host.registerHandler('PlayerSpawn', onPlayerSpawn)
	host.rcon_invoke('echo "pais.py carregado"')

def descobrirPais(player):
	# Nome do pais em ingles, ou None se for desconhecido
	try:
		pais = geo.addr_to_name(player.getAddress())
	except:
		return None
	if pais == 'Unknown':
		return None
	return pais

def descobrirIdioma(player):
	try:
		codigo = geo.addr_to_name_code2(player.getAddress())
	except:
		return IDIOMA_PADRAO
	for idioma in IDIOMAS.keys():
		if codigo in IDIOMAS[idioma]:
			return idioma
	return IDIOMA_PADRAO

def onPlayerConnect(player):
	aguardando[player.index] = 1

def onPlayerDisconnect(player):
	if aguardando.has_key(player.index):
		del aguardando[player.index]

def onPlayerSpawn(player, soldier):
	# So anuncia no primeiro respawn depois de conectar
	if not aguardando.has_key(player.index):
		return
	del aguardando[player.index]
	anunciar(player)

def limpar(nome):
	# \xa7 no nome mudaria as cores da mensagem
	nome = nome.replace('\n', ' ').replace('\r', ' ')
	return nome.replace('\xa7', '').strip()

def montar(idioma, nome, pais):
	if pais:
		texto = MENSAGEM[idioma].replace('*', COR)
		texto = texto.replace('PAIS', TRADUCAO.get(idioma, {}).get(pais, pais))
	else:
		texto = MENSAGEM_SEM_PAIS[idioma].replace('*', COR)
	# O nome entra por ultimo, para nao ser alterado pelas trocas acima
	texto = texto.replace('NOME', nome)
	if LETRA_GRANDE:
		texto = GRANDE + texto
	return texto

def anunciar(player):
	nome = limpar(player.getName())
	pais = descobrirPais(player)

	# Envia para cada jogador, um por um, no idioma dele
	for destino in bf2.playerManager.getPlayers():
		try:
			texto = montar(descobrirIdioma(destino), nome, pais)
			host.sgl_sendTextMessage(destino.index, 14, 1, texto, 0)
		except:
			# Um jogador com problema nao impede o aviso aos outros
			pass
