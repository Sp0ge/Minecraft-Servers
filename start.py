"""Pinned Fabric 26.3 runtime. Generates a new world on first launch."""
import os,pathlib,json,hashlib,shutil,sys
root=pathlib.Path('/data');root.mkdir(exist_ok=True);os.chdir(root)
if (root/'.wipe-in-progress').exists():raise RuntimeError('Interrupted wipe; restore manually')
role=os.getenv('ROLE','survival');mc='26.3';marker=root/'kiwy-runtime.json'
if (root/'world/level.dat').exists() and (not marker.exists() or json.loads(marker.read_text()).get('minecraft')!=mc):raise RuntimeError('Data folder belongs to another Minecraft version; use a fresh Fabric 26.3 data directory')
if not marker.exists():marker.write_text(json.dumps({'minecraft':mc,'loader':'fabric'}))
from season import prepare_season
prepare_season(root)
lock=json.loads(pathlib.Path('/assets/fabric-26.3/survival-mods.lock.json').read_text());mods=root/'mods';mods.mkdir(exist_ok=True)
expected={f['filename'] for f in lock['files'] if 'server' in f['sides']}|{'kiwy-fabric.jar'}
managed=mods/'.kiwy-managed.json'
for old in json.loads(managed.read_text()) if managed.exists() else []:
 if old not in expected:(mods/old).unlink(missing_ok=True)
for f in lock['files']:
 if 'server' not in f['sides']:continue
 source=pathlib.Path('/assets/fabric-26.3')/f['filename']
 if hashlib.sha512(source.read_bytes()).hexdigest()!=f['sha512']:raise RuntimeError('Checksum mismatch: '+f['filename'])
 shutil.copyfile(source,mods/f['filename'])
shutil.copyfile('/shared/kiwy-fabric.jar',mods/'kiwy-fabric.jar');managed.write_text(json.dumps(sorted(expected)))
config=root/'config';config.mkdir(exist_ok=True)
secret=pathlib.Path('/secrets/forwarding.secret').read_text().strip()
(config/'FabricProxy-Lite.toml').write_text('hackOnlineMode = true\nhackEarlySend = true\nhackMessageChain = true\nsecret = '+json.dumps(secret)+'\n')
# Remove configuration files from gameplay mods no longer used by this server.
(config/'serilum/doubledoors.json').unlink(missing_ok=True)
(config/'alternate-current.conf').unlink(missing_ok=True)
for stale in ('terralith.json','tectonic.json','lithostitched.json','vmp.properties','ferritecore.mixin.properties','lithium.properties'):
 (config/stale).unlink(missing_ok=True)
for stale_dir in ('servercore','serilum','spark'):
 shutil.rmtree(config/stale_dir,ignore_errors=True)
(config/'enchantmentsunbound.json').unlink(missing_ok=True)
voice=config/'voicechat';voice.mkdir(exist_ok=True)
sys.path.insert(0,'/assets');from voice_ports import allocate
port=allocate();(voice/'voicechat-server.properties').write_text('port='+str(port)+'\nbind_address=0.0.0.0\nvoice_host=\nmax_voice_distance=128.0\nallow_pings=true\n')
# Remove stale config files from previously installed performance/gameplay mods.
(config/'c2me.toml').unlink(missing_ok=True)
shutil.rmtree(config/'chunky',ignore_errors=True)
season=json.loads((root/'season.json').read_text())
properties={'server-port':'25565','online-mode':'false','enforce-secure-profile':'false','level-name':'world','level-seed':str(season['seed']),'level-type':'minecraft:normal','allow-nether':'true','white-list':'false','enforce-whitelist':'false','spawn-protection':'0','allow-flight':'true','max-players':os.getenv('MAX_PLAYERS','64'),'max-world-size':'29999984','view-distance':'32' if role=='survival' else '3','simulation-distance':'10' if role=='survival' else '3','gamemode':'survival','difficulty':'normal','hardcore':'false','pvp':'true','force-gamemode':'false','generate-structures':'true','initial-enabled-packs':'vanilla,fabric-convention-tags-v2','initial-disabled-packs':'','rate-limit':'0','player-idle-timeout':'0','enable-rcon':'true','rcon.port':'25575','rcon.password':pathlib.Path('/secrets/api-token').read_text().strip(),'motd':'KiwyClub - '+role,'max-tick-time':'60000','sync-chunk-writes':'true','enable-command-block':'false','pause-when-empty-seconds':'-1','entity-broadcast-range-percentage':'100'}
if role=='pvp':properties.update({'level-type':'minecraft:flat','generator-settings':json.dumps({'biome':'minecraft:plains','layers':[],'structure_overrides':[]},separators=(',',':'))})
(root/'server.properties').write_text('\n'.join(k+'='+v for k,v in properties.items())+'\n');(root/'eula.txt').write_text('eula=true\n')
os.execvp('java',['java','-XX:ActiveProcessorCount='+os.getenv('JAVA_PROCESSORS','3'),'-Xms256M','-Xmx'+os.getenv('MEMORY','4G'),'-jar','/assets/fabric-server-26.3.jar','nogui'])
