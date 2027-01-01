# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
import asyncio
import base64
import datetime
import json
import logging
import os
import random
import re2
import re
import sys
import time
import importlib
import urllib.parse
import uuid
import io
import wave
from dataclasses import dataclass
from collections import OrderedDict

import aiofiles as aiofiles
import aiohttp
import asyncpg as asyncpg
import discord
import discord.voice  # discord/__init__.py は voice を import しないので明示的に読む
from discord import AutocompleteContext, OptionChoice, VoiceChannel
from discord.ext import tasks, pages
import lavalink
import stripe
import websockets
from aiohttp import FormData, ClientTimeout
from lavalink import ClientError, NodeDisconnectedEvent, NodeReadyEvent, TrackExceptionEvent
from requests import ReadTimeout
from ko2kana import toKana
from dotenv import load_dotenv
import translators as ts
from watchfiles import watch, awatch
from lavalink.filters import Timescale

import emoji
import romajitable
import alkana
import unicodedata
from LavalinkClient import LavalinkWavelink, LavalinkPlayer
from fast_sharded_bot import FastShardedBot
import cluster_signal
import server_set_meta

load_dotenv()

token = os.environ.get("BOT_TOKEN", "BOT_TOKEN_HERE")
host = os.environ.get("VOICEVOX_HOST", "127.0.0.1:50021")
query_host = os.environ.get("VOICEVOX_QUERY_HOST", "192.168.10.8:50121")
premium_host_list = os.environ.get("VOICEVOX_HOSTS", "127.0.0.1:50021").split(",")
host_count = 0
stripe.api_key = os.environ.get("STRIPE_TOKEN", None)
is_lavalink = True
coeiroink_host = os.environ.get("COEIROINK_HOST", "127.0.0.1:50032")
sharevox_host = os.environ.get("SHAREVOX_HOST", "127.0.0.1:50025")
aivoice_host = os.environ.get("AIVOICE_HOST", "127.0.0.1:8001")
aivis_host = os.environ.get("AIVIS_HOST", "127.0.0.1:8001")
aques_host = os.environ.get("AQUES_HOST", "127.0.0.1:8001")
lighttone_host = os.environ.get("LIGHTTONE_HOST", "127.0.0.1:50101")
lavalink_host_list = os.environ.get("LAVALINK_HOST", "http://127.0.0.1:2333").split(",")
lavalink_password = os.environ.get("LAVALINK_PASSWORD", "youshallnotpass")
lavalink_uploader = os.environ.get("LAVALINK_UPLOADER", None)
use_lavalink_upload: bool = bool(os.getenv("USE_LAVALINK_UPLOAD", "True") == "True")
gpu_host = os.environ.get("GPU_HOST", host)
# VOICEVOXの声だけの下準備先。AquesTalkは query_host のまま
voicevox_query_host = os.environ.get("VOICEVOX_GPU_QUERY_HOST", query_host)
check_count_id = os.environ.get("CHECK_STATS_COUNT_ID", None)
check_premium_id = os.environ.get("CHECK_PREMIUM_ID", None)
DictChannel = 1057517276674400336
ManagerGuilds = [888020016660893726,864441028866080768]
intents = discord.Intents.none()
intents.message_content = True
intents.guilds = True
intents.voice_states = True
intents.guild_messages = True
is_use_gpu_server_time = False

# グローバル変数の初期化は init_bot_state() で行われ、bot.* 属性として保存される
# 後方互換性のため、以下でエイリアスを作成（botインスタンス作成後に設定）
_private_dict_cache = OrderedDict()
_PRIVATE_DICT_CACHE_MAX = 10000

text_limit = 50
text_limit_100 = 100
text_limit_300 = 300
text_limit_500 = 500
text_limit_1000 = 1000
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", 5432)
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS")
tips_list = ["</setvc:1083939849381359697>で自分の声、速度、ピッチを変更できます",
             "[プレミアムプラン](https://lenlino.com/?page_id=2510)(月100円～)あります",
             "[要望・不具合募集中](https://forms.gle/1TvbqzHRz6Q1vSfq9)",
             "[新規ボイスの録音協力募集中](https://lenlino.com/zunda-beta/myvoice/)",
             "使い方やコマンド一覧は[こちら](https://lenlino.com/?page_id=2171)",
             "音声が途切れる場合は音声チャンネル設定の地域を変更することで修正される場合があります",
             "[プレミアムプラン](https://lenlino.com/?page_id=2510)では開発版のずんだもんαが利用できます。追加は[BOT一覧](https://zunda.lenlino.com/bots)から可能です",
             "</server-set:1073368354942885908>で入退室、名前の読み上げ・自動接続などを設定できます",
             "コマンドが表示されない場合はDiscordアプリを最新版にすると治る場合があります",
             "VOICEVOXの音声はVOICEVOX:ずんだもんの表記を行えば配信等でも利用可能です。\n"
             "詳しくは[VOICEVOXホームページ](https://voicevox.hiroshiba.jp/term/)をご確認ください",
             "[1000円プラン](https://lenlino.com/?page_id=2510)ではVOICEVOX APIの利用が可能です。詳しくは[こちら](https://lenlino.com/zunda-beta/api-usage/)",
             "[500円以上のプラン](https://lenlino.com/?page_id=2510)ではすべてのVOICEVOX音声が高速なGPUによる生成を利用しています",
             "ボイス一覧は[こちら](https://zunda.lenlino.com/voices)",
             "[Webダッシュボード](https://zunda.lenlino.com/)から設定変更を行うことができます",
             "不具合・要望・お問い合わせは[サポートサーバー](https://discord.gg/bn2qDPSFnF)へ"]
USAGE_LIMIT_PRICE: int = int(os.getenv("USAGE_LIMIT_PRICE", 0))
GLOBAL_DICT_CHECK: bool = bool(os.getenv("GLOBAL_DICT_CHECK", "True") == "True")
BOT_NICKNAME = os.getenv("BOT_NICKNAME", "ずんだもんβ")
EEW_WEBHOOK_URL = os.getenv("EEW_WEBHOOK_URL", None)
# voice_id_list, non_premium_user, voice_choices, generating_guilds, pool は bot.* として init_bot_state() で初期化

# クラスタリング設定。CLUSTER_COUNT が未設定 or 1 なら単一プロセス(従来動作)。
CLUSTER_ID = int(os.getenv("CLUSTER_ID", "0"))
CLUSTER_COUNT = int(os.getenv("CLUSTER_COUNT", "1"))
_CLUSTER_SUFFIX = f"-c{CLUSTER_ID}" if CLUSTER_COUNT > 1 else ""
# 起動より前に発行された停止シグナルを無視するための基準時刻
_PROCESS_STARTED_AT = time.time()

# アップロード音声の最大サイズ。Discord無料枠と同じ 10MB(10 MiB)。
MAX_UPLOAD_SIZE = 10 * 1024 * 1024


def is_valid_wav(data: bytes) -> bool:
    """実体がWAVか検証する。RIFF/WAVEヘッダ確認に加え、
    wave モジュールで実際にPCM WAVとしてパースできるかまで確認する
    (ヘッダ偽装・ポリグロットを弾く)。"""
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return False
    try:
        with wave.open(io.BytesIO(data)) as w:
            w.getnchannels()
            w.getsampwidth()
            w.getframerate()
        return True
    except Exception:
        return False

logger = logging.getLogger('discord')
stream_handler = logging.StreamHandler()
stream_handler.setLevel(logging.INFO)
stream_handler.setFormatter(logging.Formatter("%(message)s"))
handler = logging.FileHandler(filename=os.path.dirname(os.path.abspath(__file__)) + "/logs/"
                                       + f'discord{_CLUSTER_SUFFIX}-{"{:%Y-%m-%d-%H-%M}".format(datetime.datetime.now())}.log',
                              encoding='utf-8', mode='w')
handler.setFormatter(logging.Formatter('%(asctime)s:%(levelname)s:%(name)s: %(message)s'))
BEHIND_NOTIFY_CHANNEL_ID = 888053573051629630
_last_behind_notify = 0

class BehindDetectHandler(logging.Handler):
    def emit(self, record):
        global _last_behind_notify
        if "websocket is" in record.getMessage() and "behind" in record.getMessage():
            now = time.time()
            if now - _last_behind_notify < 300:
                return
            _last_behind_notify = now
            try:
                ch = bot.get_channel(BEHIND_NOTIFY_CHANNEL_ID)
                if ch:
                    asyncio.ensure_future(ch.send(f"⚠️ WebSocket遅延検知: {record.getMessage()}"))
            except Exception:
                pass

logging.basicConfig(handlers=[stream_handler, handler])
logging.getLogger('discord.gateway').addHandler(BehindDetectHandler(level=logging.WARNING))

# default_conn, default_gpu_conn, premium_conn, is_use_gpu_server は bot.* として init_bot_state() で初期化

is_use_gpu_server_enabled: bool = bool(os.getenv("IS_GPU", "False") == "True")
gpu_start_time = datetime.datetime.strptime(os.getenv("START_TIME", "21:00"), "%H:%M").time()
gpu_end_time = datetime.datetime.strptime(os.getenv("END_TIME", "02:00"), "%H:%M").time()

user_dict_loc = os.getenv("DICT_LOC", os.path.dirname(os.path.abspath(__file__)) + "/user_dict")
member_cache_flags = discord.MemberCacheFlags.from_intents(intents=intents)

async def create_session():
    return aiohttp.TCPConnector(limit=0)

# Python 3.14 で asyncio.get_event_loop() の暗黙のループ生成が廃止されたため明示的に作る。
# ここで set_event_loop しておくと py-cord の Client.__init__ が同じループを拾うので、
# TCPConnector がバインドするループと bot.run() が回すループが一致する。
_main_loop = asyncio.new_event_loop()
asyncio.set_event_loop(_main_loop)
aiohttp_client_session = _main_loop.run_until_complete(create_session())

# TOTAL_SHARDS で全シャード数を固定(未設定なら従来通りDiscordから自動取得)。
# クラスタ間で必ず同じ値にすること。テスト時は小さい値(例4)を指定可能。
_total_shards_env = os.getenv("TOTAL_SHARDS")
bot = FastShardedBot(intents=intents, chunk_guilds_at_startup=False, member_cache_flags=member_cache_flags,
                     connector=aiohttp_client_session, max_messages=None,
                     shard_count=int(_total_shards_env) if _total_shards_env else None,
                     # コマンド登録(sync)はアプリ単位なので cluster 0 のみ実施。
                     # 全クラスタがsyncするとレート制限に当たるため。
                     auto_sync_commands=(CLUSTER_ID == 0))

# グローバル変数をbotインスタンスに保存（コグリロード時も永続化）
def init_bot_state():
    """Initialize bot state variables that persist across cog reloads"""
    if not hasattr(bot, 'vclist'):
        bot.vclist = {}
        bot.voice_select_dict = {}
        bot.premium_user_list = []
        bot.premium_server_list = []
        bot.premium_server_list_300 = []
        bot.premium_server_list_500 = []
        bot.premium_server_list_1000 = []
        bot.premium_guild_dict = {}
        bot.generating_guild_set = set()
        bot.voice_generate_time_list = []
        bot.voice_generate_time_list_p = []
        bot.generating_guilds = {}
        bot.counter = 0
        bot.voiceapi_counter = 0
        bot.voice_id_list = []
        bot.non_premium_user = []
        bot.voice_choices = []
        bot.pool = None
        bot.default_conn = None
        bot.default_gpu_conn = None
        bot.premium_conn = None
        bot.is_use_gpu_server = False
        bot.yomiage_queue = {}

init_bot_state()

# 後方互換性のため、グローバル変数としてbot属性への参照を作成
# コグではbot.変数名を使用し、main.pyの既存コードではグローバル変数名をそのまま使用可能
vclist = bot.vclist
voice_select_dict = bot.voice_select_dict
premium_user_list = bot.premium_user_list
premium_server_list = bot.premium_server_list
premium_server_list_300 = bot.premium_server_list_300
premium_server_list_500 = bot.premium_server_list_500
premium_server_list_1000 = bot.premium_server_list_1000
premium_guild_dict = bot.premium_guild_dict
generating_guild_set = bot.generating_guild_set
voice_generate_time_list = bot.voice_generate_time_list
voice_generate_time_list_p = bot.voice_generate_time_list_p
generating_guilds = bot.generating_guilds
voice_id_list = bot.voice_id_list
non_premium_user = bot.non_premium_user
voice_choices = bot.voice_choices
yomiage_queue = bot.yomiage_queue

class LavalinkVoiceClient(discord.voice.VoiceProtocol):
    """
    This is the preferred way to handle external voice sending
    This client will be created via a cls in the connect method of the channel
    see the following documentation:
    https://discordpy.readthedocs.io/en/latest/api.html#voiceprotocol
    """

    def __init__(self, client: discord.Client, channel: discord.abc.Connectable):
        self.client = client
        self.channel = channel
        self.guild_id = channel.guild.id
        self._destroyed = False

        if not hasattr(self.client, 'lavalink'):
            # Instantiate a client if one doesn't exist.
            # We store it in `self.client` so that it may persist across cog reloads,
            # however this is not mandatory.
            self.client.lavalink = lavalink.Client(client.user.id)
            # Register lavalink event hooks once if not registered yet
            if not hasattr(self.client, '_ll_hooks_registered'):
                try:
                    self.client.lavalink.add_event_hook(_ll_on_node_ready, event=NodeReadyEvent)
                    self.client.lavalink.add_event_hook(_ll_on_node_disconnected, event=NodeDisconnectedEvent)
                    setattr(self.client, '_ll_hooks_registered', True)
                except Exception as e:
                    logger.error(f'Failed to register lavalink hooks in VoiceClient: {e}')
            """Connect to our Lavalink nodes."""
            if is_lavalink is False:
                print("lavalink無効")
                return
            nodes = []
            for lavalink_host in lavalink_host_list:
                print(f'{lavalink_host.split(":")[0].replace("http://", "")} {int(lavalink_host.split(":")[1])}')
                self.client.lavalink.add_node(host=lavalink_host.split(":")[0].replace("http://", ""),
                                              port=int(lavalink_host.split(":")[1]),
                                              password=lavalink_password, region='us', name='default-node')

        # Create a shortcut to the Lavalink client here.
        self.lavalink = self.client.lavalink

    @property
    def node(self):
        """Return a healthy node from the lavalink client, falling back to any node."""
        if hasattr(self, 'lavalink') and hasattr(self.lavalink, 'node_manager'):
            nodes = list(self.lavalink.node_manager.nodes)
            if nodes:
                healthy = [n for n in nodes if getattr(n, 'available', False)]
                return (healthy[0] if healthy else nodes[0])
        return None

    @property
    def guild(self):
        """Return the guild associated with this voice client."""
        return self.channel.guild if self.channel else None

    @property
    def playing(self):
        """Return whether the player is currently playing audio."""
        player = self.lavalink.player_manager.get(self.guild_id)
        return player is not None and player.is_playing

    @property
    def connected(self):
        """Return whether the client is connected to a voice channel."""
        player = self.lavalink.player_manager.get(self.guild_id)
        return player is not None and player.is_connected

    async def play(self, track, filters=None, **kwargs):
        """Play a track with the specified filters."""
        player = self.lavalink.player_manager.get(self.guild_id)
        if player is None:
            raise ValueError("No player available for this guild")

        # Apply filters if provided
        if filters is not None and hasattr(player, 'filters'):
            for filter_name, filter_instance in filters.__dict__.items():
                if hasattr(filter_instance, 'active') and filter_instance.active:
                    if not hasattr(player.filters, filter_name):
                        continue
                    player_filter = getattr(player.filters, filter_name)
                    if hasattr(filter_instance, 'to_dict'):
                        filter_dict = filter_instance.to_dict()
                        for key, value in filter_dict.items():
                            if hasattr(player_filter, key):
                                setattr(player_filter, key, value)
                    player_filter.active = True

            # Apply the filters to the player
            await player._apply_filters()

        # Play the track
        await player.play(track, **kwargs)
        return player

    async def on_voice_server_update(self, data):
        if not data.get('endpoint'):
            return
        # the data needs to be transformed before being handed down to
        # voice_update_handler
        lavalink_data = {
            't': 'VOICE_SERVER_UPDATE',
            'd': data
        }
        try:
            await self.lavalink.voice_update_handler(lavalink_data)
        except (lavalink.errors.RequestError, asyncio.TimeoutError, aiohttp.ClientError) as e:
            logger.warning(f"Lavalink voice update failed (guild={self.guild_id} endpoint={data.get('endpoint')!r}): {e!r}. Destroying stale player.")
            try:
                await self._destroy()
            except Exception:
                pass

    async def on_voice_state_update(self, data):
        channel_id = data.channel_id

        if not channel_id:
            await self._destroy()
            return

        guild = self.client.get_guild(self.guild_id)
        self.channel = guild.get_channel(int(channel_id)) if guild else self.channel

        # the data needs to be transformed before being handed down to
        # voice_update_handler
        lavalink_data = {
            't': 'VOICE_STATE_UPDATE',
            'd': data
        }

        await self.lavalink.voice_update_handler(lavalink_data)

    async def connect(self, *, timeout: float, reconnect: bool, self_deaf: bool = False, self_mute: bool = False) -> None:
        """
        Connect the bot to the voice channel and create a player_manager
        if it doesn't exist yet.
        """
        # ensure there is a player_manager when creating a new voice_client
        self.lavalink.player_manager.create(guild_id=self.channel.guild.id)
        await self.channel.guild.change_voice_state(channel=self.channel, self_mute=self_mute, self_deaf=self_deaf)

    async def disconnect(self, *, force: bool = False) -> None:
        """
        Handles the disconnect.
        Cleans up running player and leaves the voice client.
        """
        player = self.lavalink.player_manager.get(self.channel.guild.id)

        # no need to disconnect if we are not connected
        if not force and not player.is_connected:
            return

        # None means disconnect
        await self.channel.guild.change_voice_state(channel=None)

        # update the channel_id of the player to None
        # this must be done because the on_voice_state_update that would set channel_id
        # to None doesn't get dispatched after the disconnect
        player.channel_id = None
        await self._destroy()

    async def _destroy(self):
        self.cleanup()

        if self._destroyed:
            # Idempotency handling, if `disconnect()` is called, the changed voice state
            # could cause this to run a second time.
            return

        self._destroyed = True

        try:
            await self.lavalink.player_manager.destroy(self.guild_id)
        except ClientError:
            pass

# Set up global exception handler
def global_exception_handler(exctype, value, traceback):
    sys.__excepthook__(exctype, value, traceback)

sys.excepthook = global_exception_handler

# Set up asyncio exception handler
def asyncio_exception_handler(loop, context):
    exception = context.get('exception')

# Lavalink event hooks for node lifecycle
async def _ll_on_node_ready(event):
    try:
        node = getattr(event, 'node', None)
        name = getattr(node, 'name', 'unknown')
        logger.info(f'Lavalink node ready: {name}')
    except Exception as e:
        logger.error(f'Lavalink node ready hook error: {e}')

async def _ll_on_node_disconnected(event):
    try:
        node = getattr(event, 'node', None)
        name = getattr(node, 'name', 'unknown')
        code = getattr(event, 'code', None)
        reason = getattr(event, 'reason', None)
        logger.warning(f'Lavalink node disconnected: {name} code={code} reason={reason}')

        # Try to migrate players that were using this node to another healthy node
        from typing import Optional
        def pick_healthy_node(exclude=None) -> Optional[object]:
            try:
                nodes = list(bot.lavalink.nodes)
                healthy = [n for n in nodes if getattr(n, 'available', False) and n is not exclude]
                if healthy:
                    return healthy[0]
                # Fallback to any node that isn't the excluded one
                for n in nodes:
                    if n is not exclude:
                        return n
            except Exception:
                pass
            return None

        if node is None:
            return

        # Collect players bound to the disconnected node
        players = list(getattr(bot.lavalink.player_manager, 'players', {}).values())
        affected = [p for p in players if getattr(p, 'node', None) is node]
        if not affected:
            return

        target_node = pick_healthy_node(exclude=node)
        if target_node is None:
            logger.error('No healthy Lavalink node available for failover. Players will be paused until a node is back.')
            return

        for p in affected:
            try:
                # Snapshot playback state
                current = getattr(p, 'current', None)
                position = getattr(p, 'position', 0) or 0
                paused = getattr(p, 'paused', False)
                volume = getattr(p, 'volume', 100)
                filters = getattr(p, 'filters', None)

                # Switch player to target node
                await p.change_node(target_node)

                # Reapply filters and volume where possible
                try:
                    if filters is not None:
                        await p._apply_filters()
                except Exception:
                    pass
                try:
                    if volume is not None:
                        await p.set_volume(volume)
                except Exception:
                    pass

                # Resume playback if there was a track
                if current is not None:
                    # Start slightly earlier to avoid cut at boundaries
                    start_ms = max(0, int(position) - 250)
                    await p.play(current, start=start_ms)
                    if paused:
                        await p.set_pause(True)

                logger.info(f'Migrated guild {p.guild_id} player to node {getattr(target_node, "name", "unknown")} from {name}')
            except Exception as migrate_err:
                logger.error(f'Failed to migrate player for guild {getattr(p, "guild_id", "?")}: {migrate_err}')
    except Exception as e:
        logger.error(f'Lavalink node disconnect hook error: {e}')

async def _ll_on_track_exception(event):
    logger.error(f"再生失敗: guild={event.player.guild_id} {(event.message or '')[:60]} / {event.cause}")

async def connect_nodes():
    """Connect to our Lavalink nodes."""
    if is_lavalink is False:
        print("lavalink無効")
        return

    # Create a client instance
    if not hasattr(bot, 'lavalink'):
        bot.lavalink = lavalink.Client(bot.user.id)

    # Register lavalink event hooks once
    if not hasattr(bot, '_ll_hooks_registered'):
        try:
            bot.lavalink.add_event_hook(_ll_on_node_ready, event=NodeReadyEvent)
            bot.lavalink.add_event_hook(_ll_on_node_disconnected, event=NodeDisconnectedEvent)
            bot.lavalink.add_event_hook(_ll_on_track_exception, event=TrackExceptionEvent)
            setattr(bot, '_ll_hooks_registered', True)
        except Exception as e:
            logger.error(f'Failed to register lavalink hooks: {e}')

    # Add nodes
    for lavalink_host in lavalink_host_list:
        host_text = lavalink_host.replace("http://", "")
        bot.lavalink.add_node(
            host=host_text.split(":")[0],
            port=int(host_text.split(":")[1]),
            password=lavalink_password,
            region='us',
            name='default-node'
        )
    print(f"Node count: {len(bot.lavalink.nodes)}")

_main_loop.set_exception_handler(asyncio_exception_handler)


async def initdatabase():
    async with bot.pool.acquire() as conn:
        await conn.set_type_codec("jsonb", schema="pg_catalog", encoder=json.dumps, decoder=json.loads)
        await conn.execute('CREATE TABLE IF NOT EXISTS voice(id char(20), voiceid char(4));')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS readname char(15);')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS is_premium boolean;')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS speed char(3);')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS pitch char(3);')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS premium_guild1 char(20);')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS premium_guild2 char(20);')
        await conn.execute('ALTER TABLE voice ADD COLUMN IF NOT EXISTS premium_guild3 char(20);')
        await conn.execute('CREATE TABLE IF NOT EXISTS guild(id char(20), is_premium boolean);')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_joinoutread boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS auto_join jsonb;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_reademoji boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_readname boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_readjoin boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_readurl boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_readsan boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_joinnotice boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_eew boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_readforward boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS join_text text;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS leave_text text;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_translate boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_readmention boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_skip_repeat_name boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS is_queue_speedup boolean;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS member_voices jsonb;')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS premium_user char(20);')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS lang char(2);')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS mute_list bigint[];')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS mute_voice bigint[];')
        await conn.execute('ALTER TABLE guild ADD COLUMN IF NOT EXISTS text_limit char(4);')
        # クラスタ毎の接続数/導入数を集計するためのテーブル(複数botでDB共有するため bot_id で分離)
        await conn.execute(
            '''CREATE TABLE IF NOT EXISTS cluster_stats(
                bot_id bigint,
                cluster_id int,
                guild_count int,
                voice_count int,
                updated_at timestamptz
            );''')
        # 旧スキーマ(cluster_id単独PK)からの移行: bot_id列追加 & 旧PK削除
        await conn.execute('ALTER TABLE cluster_stats ADD COLUMN IF NOT EXISTS bot_id bigint;')
        await conn.execute('ALTER TABLE cluster_stats DROP CONSTRAINT IF EXISTS cluster_stats_pkey;')


async def init_voice_list():
    headers = {'Content-Type': 'application/json', }
    json = []
    async with aiohttp.ClientSession() as session:

        async with session.get(
            f'http://{host}/speakers',
            headers=headers,
            timeout=10
        ) as response2:
            json2: list = await response2.json()
            for voice_info in json2:
                voice_info["name"] = "VOICEVOX:" + voice_info["name"]
            json.extend(json2)
        try:
            async with session.get(
                f'http://{aivoice_host}/speakers',
                headers=headers,
                timeout=10
            ) as response3:
                json2: list = await response3.json()
                for voice_info in json2:
                    voice_info["name"] = "A.I.VOICE:" + voice_info["name"]
                    for style_info in voice_info["styles"]:
                        style_info["id"] += 3000

                json.extend(json2)
        except:
            print("AIVOICE接続なし")
        try:
            async with session.get(
                f'http://{aques_host}/speakers',
                headers=headers,
                timeout=10
            ) as response3:
                json2: list = await response3.json()
                for voice_info in json2:
                    voice_info["name"] = "AquesTalk:" + voice_info["name"]
                    for style_info in voice_info["styles"]:
                        style_info["id"] += 4000

                json.extend(json2)
        except:
            print("AquesTalk接続なし")
        try:
            async with session.get(
                f'http://{aivis_host}/speakers',
                headers=headers,
                timeout=10
            ) as response3:
                json2: list = await response3.json()
                for voice_info in json2:
                    voice_info["name"] = "Aivis:" + voice_info["name"]
                    for style_info in voice_info["styles"]:
                        style_info["id"] += 5000

                json.extend(json2)
        except:
            print("Aivis接続なし")
        try:
            async with session.get(
                f'http://{lighttone_host}/speakers',
                headers=headers,
                timeout=10
            ) as response3:
                json2: list = await response3.json()
                for voice_info in json2:
                    voice_info["name"] = "LightTone:" + voice_info["name"]
                    for style_info in voice_info["styles"]:
                        style_info["id"] += 6000

                json.extend(json2)
        except:
            print("LightTone接続なし")
        try:
            async with session.get(
                f'http://{coeiroink_host}/speakers',
                headers=headers,
                timeout=10
            ) as response3:
                json2: list = await response3.json()
                for voice_info in json2:
                    voice_info["name"] = "COEIROINK:" + voice_info["name"]
                    for style_info in voice_info["styles"]:
                        style_info["id"] += 1000

                json.extend(json2)
        except:
            print("COEIROINK接続なし")
        try:
            async with session.get(
                f'http://{sharevox_host}/speakers',
                headers=headers,
                timeout=10
            ) as response3:
                json2: list = await response3.json()
                for voice_info in json2:
                    voice_info["name"] = "SHAREVOX:" + voice_info["name"]
                    for style_info in voice_info["styles"]:
                        style_info["id"] += 2000

                json.extend(json2)
        except:
            print("SHAREVOX接続なし")

    global voice_id_list
    global voice_choices
    voice_id_list = json
    voice_choices.clear()  # 既存の選択肢をクリア
    for voice_info in voice_id_list:
        for style_info in voice_info["styles"]:
            voice_choices.append(f"{voice_info['name']}({style_info['name']}) id:{style_info['id']}")

    print(f"ボイス数: {len(voice_choices)}")
    print(voice_id_list)


class VoiceSelectView(discord.ui.Select):
    def __init__(self, default=None, id_list=voice_id_list, start=0, end=0):
        self.end = end
        self.start = start
        options = []
        for i in [discord.SelectOption(label=e) for e in [d["name"] for d in id_list]]:
            if i.label == default:
                i.default = True
            options.append(i)

        super().__init__(placeholder='Voice', min_values=1, max_values=1, options=options)

    async def callback(self, interaction):  # the function called when the user is done selecting options
        await interaction.response.edit_message(view=HogeList(name=self.values[0], start=self.start, end=self.end))


class HogeList(discord.ui.View):
    def __init__(self, name=None, start=0, end=0, user_id=None):
        super().__init__(disable_on_timeout=True)
        self.add_item(VoiceSelectView(default=name, id_list=voice_id_list[start:end], start=start, end=end))
        self.add_item(VoiceSelectView2(name=name, start=start))
        if user_id is not None:
            self.user_id = user_id

    async def on_timeout(self) -> None:
        """Override the default on_timeout to handle the case when the message has been deleted."""
        try:
            await super().on_timeout()
        except discord.errors.NotFound:
            pass

    @discord.ui.button(label="ピッチを変更", style=discord.ButtonStyle.secondary, row=2)
    async def change_pitch_button(self, button: discord.ui.Button, interaction: discord.Interaction):
        if hasattr(self, 'user_id') and interaction.user.id != self.user_id:
            await interaction.response.send_message("このボタンは使用できません。", ephemeral=True)
            return
        await interaction.response.send_modal(ChangePitchModal(title="ピッチ変更"))

    @discord.ui.button(label="速度を変更", style=discord.ButtonStyle.secondary, row=2)
    async def change_speed_button(self, button: discord.ui.Button, interaction: discord.Interaction):
        if hasattr(self, 'user_id') and interaction.user.id != self.user_id:
            await interaction.response.send_message("このボタンは使用できません。", ephemeral=True)
            return
        await interaction.response.send_modal(ChangeSpeedModal(title="速度変更"))


class VoiceSelectView2(discord.ui.Select):
    def __init__(self, name, start=1):
        options = []
        self.name = name
        for i in (list(filter(lambda item: item['name'] == self.name, voice_id_list))[0]["styles"]):
            options.append(discord.SelectOption(label=i["name"]))

        super().__init__(placeholder='Style', min_values=1, max_values=1, options=options)

    async def callback(self,
                       interaction: discord.Interaction):  # the function called when the user is done selecting options
        id = list(filter(lambda item2: item2["name"] == self.values[0],
                         (list(filter(lambda item: item['name'] == self.name, voice_id_list))[0]["styles"])))[0]["id"]
        embed = discord.Embed(
            title="**Changed voice**",
            description=f"**{self.name}({self.values[0]})** id:{id}に変更したのだ",
            color=discord.Colour.brand_green(),
        )
        is_premium: bool = str(interaction.user.id) in premium_user_list
        if not await can_use_voice(id, interaction.user.id, interaction.guild_id):
            embed = discord.Embed(
                title="**Error**",
                description=f"この音声は[プレミアムプラン](https://lenlino.com/?page_id=2510)限定です",
                color=discord.Colour.brand_red(),
            )
            if 5000 > int(id) >= 4000:
                embed.description = f"AquesTalk: {AQUES_FREE_NOTE}"
            await interaction.response.send_message(embed=embed)
            await interaction.message.delete()
            return
        else:
            await setdatabase(interaction.user.id, "voiceid", str(id))
        if 4000 > int(id) >= 3000:
            embed.description = f"**{self.name}({self.values[0]})** id:{id}に変更したのだ\n**A.I.VOICEは録音・配信での利用はできません**"
        elif 5000 > int(id) >= 4000:
            embed.description = f"**{self.name}({self.values[0]})** id:{id}に変更したのだ\n**AquesTalkは録音した音声を商用使用する場合、[使用ライセンス](https://store.a-quest.com/items/7413986)が必要です**"
            if is_premium is not True:
                embed.description += f"\n{AQUES_FREE_NOTE}"
        elif int(id) not in free_voice_list and is_premium is not True and 1000 > int(id):
            embed.description = f"**{self.name}({self.values[0]})** id:{id}に変更したのだ\n(この音声は無料プランでは混雑時、ずんだもんに切り替わります)"
        #print(f"**{self.name}({self.values[0]})**")
        await interaction.response.send_message(embed=embed)
        await interaction.message.delete()


class ActivateButtonView(discord.ui.View):  # Create a class called MyView that subclasses discord.ui.View

    def __init__(self):
        super().__init__(timeout=None)  # timeout of the view must be set to None

    @discord.ui.button(label="Activate", style=discord.ButtonStyle.primary, custom_id="activate_button")
    async def activate_button_callback(self, button, interaction):
        await interaction.response.send_modal(ActivateModal(title="Activate"))

    @discord.ui.button(label="API TOKEN生成(1000円プラン用)", style=discord.ButtonStyle.primary,
                       custom_id="api_token_button")
    async def token_button_callback(self, button, interaction):
        await interaction.response.defer()
        embed = discord.Embed(title="Failed",
                              description="有効な[プレミアムプラン](https://lenlino.com/?page_id=2510)が存在しないかアクティベートされていないのだ。")
        if str(interaction.user.id) not in premium_user_list:
            await interaction.followup.send(embeds=[embed], ephemeral=True)
            return
        target_subscription = []
        for subscription in stripe.Subscription.search(
            query=f"status:'active' AND metadata['discord_user_id']:'{interaction.user.id}'").auto_paging_iter():
            target_subscription.append(subscription)
            break
        for subscription in stripe.Subscription.search(
            query=f"status:'trialing' AND metadata['discord_user_id']:'{interaction.user.id}'").auto_paging_iter():
            target_subscription.append(subscription)
            break

        amount = target_subscription[0]["plan"]["amount"]

        if amount < 1000:
            embed.description = "1000円未満のプランのため発行が行えなかったのだ。"
            await interaction.followup.send(embeds=[embed], ephemeral=True)
            return
        subscription_id = target_subscription[0]["id"]
        api_token = uuid.uuid4()
        stripe.Subscription.modify(subscription_id, metadata={"voicevox_token": str(api_token)})
        embed.title = "Success"
        embed.description = "APIトークンを発行したのだ。利用方法などはホームページをご確認くださいなのだ。"
        embed.add_field(name="Token", value=str(api_token))
        await interaction.followup.send(embeds=[embed], ephemeral=True)


class ActivateModal(discord.ui.Modal):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

        self.add_item(
            discord.ui.InputText(label="メールアドレスを入力してくださいなのだ。(登録状況の参照にのみ使用されます。)"))

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer()
        mail = self.children[0].value
        customer: list = stripe.Customer.search(query=f"email: '{mail}'")["data"]
        if len(customer) == 0:
            embed = discord.Embed(title="fail", color=discord.Colour.brand_red())
            embed.description = "ユーザーが存在しないのだ。"
            await interaction.followup.send(embeds=[embed], ephemeral=True)
            return
        customer_ids = []
        for customer_set in customer:
            customer_ids.append(customer_set["id"])
        target_subscription = []
        for subscription in stripe.Subscription.search(
            query=f"status:'active' AND metadata['discord_user_id']:null").auto_paging_iter():
            if subscription["customer"] in customer_ids:
                target_subscription.append(subscription)
                break
        if len(target_subscription) == 0:
            if str(interaction.user.id) in premium_user_list:
                embed = discord.Embed(title="success", color=discord.Colour.brand_green())
                embed.description = "すでにアクティベート済みなのだ"
                await interaction.followup.send(embeds=[embed], ephemeral=True)
                return
            embed = discord.Embed(title="fail", color=discord.Colour.brand_red())
            embed.description = "有効なサブスクリプションが存在しないのだ"
            await interaction.followup.send(embeds=[embed], ephemeral=True)
            return

        subscription_id = target_subscription[0]["id"]
        stripe.Subscription.modify(subscription_id, metadata={"discord_user_id": interaction.user.id})
        embed = discord.Embed(title="success", color=discord.Colour.brand_green())
        embed.description = "[プレミアムプラン](https://lenlino.com/?page_id=2510)への登録が完了したのだ"
        amount = target_subscription[0]["plan"]["amount"]
        add_premium_user(interaction.user.id, amount)
        if amount == 100:
            await interaction.user.add_roles(discord.Object(1057789025731235860))
        elif amount == 300:
            await interaction.user.add_roles(discord.Object(1079176775675941064))
        elif amount == 500:
            await interaction.user.add_roles(discord.Object(1076650449534451792))
        elif amount == 1000:
            await interaction.user.add_roles(discord.Object(1057789043540242523))
        await interaction.followup.send(embeds=[embed], ephemeral=True)


class ChangePitchModal(discord.ui.Modal):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.add_item(discord.ui.InputText(label="ピッチ (-100〜100)", placeholder="0"))

    async def callback(self, interaction: discord.Interaction):
        try:
            pitch = int(self.children[0].value)
            await setdatabase(interaction.user.id, "pitch", str(pitch))
            embed = discord.Embed(
                title="**Changed pitch**",
                description=f"読み上げピッチを {pitch} に変更したのだ",
                color=discord.Colour.brand_green(),
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except ValueError:
            embed = discord.Embed(
                title="**Error**",
                description="ピッチは数字なのだ",
                color=discord.Colour.brand_red(),
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)


class ChangeSpeedModal(discord.ui.Modal):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.add_item(discord.ui.InputText(label="速度 (50以上)", placeholder="100"))

    async def callback(self, interaction: discord.Interaction):
        try:
            speed = int(self.children[0].value)
            if speed < 50:
                embed = discord.Embed(
                    title="**Error**",
                    description="speedは50以上の数字で設定できるのだ",
                    color=discord.Colour.brand_red(),
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            await setdatabase(interaction.user.id, "speed", str(speed))
            embed = discord.Embed(
                title="**Changed speed**",
                description=f"読み上げ速度を {speed} に変更したのだ",
                color=discord.Colour.brand_green(),
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except ValueError:
            embed = discord.Embed(
                title="**Error**",
                description="速度は数字なのだ",
                color=discord.Colour.brand_red(),
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)


def add_premium_user(user_id, amount):
    premium_user_list.append(str(user_id))
    if amount == 300:
        premium_server_list_300.append(str(user_id))
    elif amount == 500:
        premium_server_list_500.append(str(user_id))
    elif amount == 1000:
        premium_server_list_1000.append(str(user_id))


@bot.slash_command(description="読み上げを開始・終了するのだ")
async def vc(ctx):
    await ctx.defer()
    if ctx.author.voice is None:
        await ctx.send_followup("音声チャンネルに入っていないため操作できないのだ。")
        return
    if ctx.guild.voice_client is not None and ctx.guild.voice_client.connected and ctx.guild.id in vclist:
        del vclist[ctx.guild.id]
        remove_premium_guild_dict(ctx.guild.id)
        await ctx.guild.voice_client.disconnect()
        embed = discord.Embed(
            title="Disconnect",
            color=discord.Colour.brand_red()
        )
        if await getdatabase(ctx.guild.id, "is_joinnotice", True, "guild"):
            await ctx.send_followup(embed=embed)
        else:
            await ctx.send_followup(embed=embed, delete_after=0)
        return
    else:
        guild_premium_user_id = int(await getdatabase(ctx.guild.id, "premium_user", 0, "guild"))
        if ctx.author.voice.channel.user_limit != 0 and ctx.author.voice.channel.user_limit <= len(
            ctx.author.voice.channel.members):
            embed = discord.Embed(
                title="Error",
                color=discord.Colour.brand_red(),
                description="満員で入れないのだ。"

            )

            await ctx.send_followup(embed=embed)
            return
        elif (ctx.author.voice.channel.permissions_for(ctx.me)).connect is False:
            embed = discord.Embed(
                title="Error",
                color=discord.Colour.brand_red(),
                description="接続の権限がないのだ。"
            )
            await ctx.send_followup(embed=embed)
            return
        elif ctx.me.timed_out is True:
            embed = discord.Embed(
                title="Error",
                color=discord.Colour.brand_red(),
                description="タイムアウトなのだ。"
            )
            await ctx.send_followup(embed=embed)
            return
        elif (USAGE_LIMIT_PRICE > 0 and (
            await is_premium_check(ctx.author.id, USAGE_LIMIT_PRICE) or await is_premium_check(guild_premium_user_id,
                                                                                               USAGE_LIMIT_PRICE)) is False):
            embed = discord.Embed(
                title="Error",
                color=discord.Colour.brand_red(),
                description=f"{USAGE_LIMIT_PRICE}円以上のプランが必要なのだ"
            )
            await ctx.send_followup(embed=embed)
            return

        if is_lavalink:
            try:
                # Check if already connected to a voice channel
                if ctx.guild.voice_client is not None:
                    logger.error("Already connected to a voice channel, using existing connection")
                    await ctx.guild.voice_client.disconnect(force=True)
                    await asyncio.sleep(2)
                    await ctx.author.voice.channel.connect(cls=LavalinkVoiceClient)
                    vclist[ctx.guild.id] = ctx.channel.id
                else:
                    await ctx.author.voice.channel.connect(cls=LavalinkVoiceClient)
                    vclist[ctx.guild.id] = ctx.channel.id
            except Exception as e:
                logger.error(e)
                logger.error("接続エラー")
                await ctx.send_followup("現在起動中です。")
                return
        else:
            await ctx.author.voice.channel.connect()
            vclist[ctx.guild.id] = ctx.channel.id
        '''if (ctx.author.voice.channel.permissions_for(ctx.guild.me)).deafen_members:
            await ctx.me.edit(deafen=True)'''
        embed = discord.Embed(
            title="Connect",
            color=discord.Colour.brand_green(),
            description="tips: " + random.choice(tips_list)
        )
        if ctx.guild.id in premium_server_list:
            premium_server_list.remove(ctx.guild.id)
        if str(ctx.author.id) in premium_user_list:
            premium_server_list.append(ctx.guild.id)
            embed.set_author(name=f"Premium {await add_premium_guild_dict(ctx.author.id, ctx.guild.id)}")
        elif str(
            int(guild_premium_user_id)) in premium_user_list:
            premium_server_list.append(ctx.guild.id)
            embed.set_author(name=f"Premium {await add_premium_guild_dict(str(guild_premium_user_id), ctx.guild.id)}")
        if await getdatabase(ctx.guild.id, "is_joinnotice", True, "guild"):
            await ctx.send_followup(embed=embed)
        else:
            await ctx.send_followup(embed=embed, delete_after=0)
        return


@bot.slash_command(description="今の読み上げをスキップするのだ", name="skip")
async def skip_reading(ctx: discord.ApplicationContext):
    """Skips the currently playing TTS in this guild."""
    await ctx.defer()

    # Preconditions: must be connected and user should share the voice channel with the bot
    vc = ctx.guild.voice_client
    if vc is None or not vc.connected:
        embed = discord.Embed(title="Skip", description="ボイスチャンネルに接続していないのだ。", color=discord.Colour.brand_red())
        await ctx.send_followup(embed=embed)
        return

    if ctx.author.voice is None or ctx.author.voice.channel != vc.channel:
        embed = discord.Embed(title="Skip", description="同じボイスチャンネルにいないため操作できないのだ。", color=discord.Colour.brand_red())
        await ctx.send_followup(embed=embed)
        return

    skipped = False
    try:
        if is_lavalink:
            # Use the underlying lavalink player to stop current track
            try:
                ll_player = bot.lavalink.player_manager.get(ctx.guild.id)
            except Exception:
                ll_player = None
            if ll_player and getattr(ll_player, 'is_playing', False):
                await ll_player.stop()
                skipped = True
        else:
            # Use discord.py voice client stop
            if hasattr(vc, 'is_playing') and vc.is_playing():
                vc.stop()
                skipped = True
    except Exception as e:
        logger.error(f"Skip error: {e}")

    embed = discord.Embed(title="Skip", description="今の読み上げをスキップしたのだ。",
                          color=discord.Colour.brand_green())
    await ctx.send_followup(embed=embed)


async def add_premium_guild_dict(search_id: str, guild_id: str):
    if await is_premium_check(search_id, 1000):
        premium_guild_dict[guild_id] = 1000
        return 1000
    elif await is_premium_check(search_id, 500):
        premium_guild_dict[guild_id] = 500
        return 500
    elif await is_premium_check(search_id, 300):
        premium_guild_dict[guild_id] = 300
        return 300
    elif await is_premium_check(search_id, 100):
        premium_guild_dict[guild_id] = 100
        return 100
    return 0


def remove_premium_guild_dict(id: str):
    premium_guild_dict.pop(id, None)


def _voice_name_by_id(voice_id):
    """ボイスIDから "話者(スタイル)" を引く。見つからなければ空文字。"""
    for speaker in voice_id_list:
        for style in speaker["styles"]:
            if str(style["id"]) == str(voice_id):
                return f"{speaker['name']}({style['name']})"
    return ""


def _voice_id_from_choice(text):
    """voice_choices の "話者(スタイル) id:3" から 3 を取り出す。"""
    m = re.search(r"id\s*:\s*(\d+)\s*$", str(text))
    return m.group(1) if m else None


async def _get_user_setting(ctx: AutocompleteContext, column, default):
    """/set はユーザー設定なので voice テーブルを引く。char(n) のパディングを除く。"""
    raw = await getdatabase(ctx.interaction.user.id, column, default)
    return str(raw if raw is not None else default).strip()


async def _set_voice_choices(ctx: AutocompleteContext):
    choices = []
    current_id = None
    if not ctx.value:
        current_id = await _get_user_setting(ctx, "voiceid", "3")
        name = _voice_name_by_id(current_id) or f"id:{current_id}"
        choices.append(OptionChoice(name=f"現在の設定: {name}"[:100], value=current_id))
    query = str(ctx.value or "").lower()
    for choice in voice_choices:
        text = str(choice)
        if query and query not in text.lower():
            continue
        voice_id = _voice_id_from_choice(text)
        if voice_id is None or voice_id == current_id:
            continue
        choices.append(OptionChoice(name=text[:100], value=voice_id))
        if len(choices) >= 25:
            break
    return choices[:25]


async def _set_number_choices(ctx: AutocompleteContext, key):
    """speed / pitch は現在値と既定値だけ出す。"""
    if ctx.value:
        return []
    default = "100" if key == "speed" else "0"
    current = await _get_user_setting(ctx, key, default)
    choices = [OptionChoice(name=f"現在の設定: {current}", value=current)]
    if current != default:
        choices.append(OptionChoice(name=f"既定値: {default}", value=default))
    return choices


async def _set_premium_guild_choices(ctx: AutocompleteContext, key):
    delete_choice = OptionChoice(name="delete (このスロットのプレミアム設定を解除)", value="delete")
    if ctx.value:
        return [delete_choice] if "delete".startswith(str(ctx.value).lower()) else []
    current = await _get_user_setting(ctx, key, "0")
    if current in ("", "0"):
        label = "未設定"
    else:
        # get_guild はこのクラスタ担当のサーバーしか返さない。引けなければIDのみ表示する
        guild = bot.get_guild(int(current)) if current.isdecimal() else None
        label = f"{guild.name} (id:{current})" if guild else f"id:{current}"
    return [OptionChoice(name=f"現在の設定: {label}"[:100], value=current or "0"), delete_choice]


async def set_value_autocomplete(ctx: AutocompleteContext):
    """/set の value 候補。未入力のときは先頭に現在の設定を出す。"""
    key = ctx.options.get("key")
    try:
        if key == "voice":
            return await _set_voice_choices(ctx)
        if key in ("speed", "pitch"):
            return await _set_number_choices(ctx, key)
        if key in ("premium_guild1", "premium_guild2", "premium_guild3"):
            return await _set_premium_guild_choices(ctx, key)
    except Exception as e:
        logger.warning(f"/set の候補生成に失敗 ({key}): {e}")
    return []


@bot.slash_command(description="色々な設定なのだ", name="set")
async def set_command(ctx, key: discord.Option(str, choices=[
    discord.OptionChoice(name="ボイス(voice)", value="voice"),
    discord.OptionChoice(name="速度(speed)", value="speed"),
    discord.OptionChoice(name="ピッチ(pitch)", value="pitch"),
    discord.OptionChoice(name="プレミアム利用サーバー1(premium_guild1)", value="premium_guild1"),
    discord.OptionChoice(name="プレミアム利用サーバー2(premium_guild2)", value="premium_guild2"),
    discord.OptionChoice(name="プレミアム利用サーバー3(premium_guild3)", value="premium_guild3")],
                                       description="設定項目"),
              value: discord.Option(str, description="設定値", required=False,
                                    autocomplete=set_value_autocomplete)):
    await ctx.defer()
    if key == "voice":
        if value is None:
            test_pages = []
            for i in range(-(-len(voice_id_list) // 25)):
                name = None
                if i == 0:
                    name = "VOICEVOX:ずんだもん"
                else:
                    name = voice_id_list[i * 25]["name"]
                test_pages.append(pages.Page(content="ボイス・スタイルを選択してください。",
                                             custom_view=HogeList(name=name, start=i * 25, end=((i + 1) * 25))))
            paginator = pages.Paginator(pages=test_pages)
            await paginator.respond(ctx.interaction)
            return
        else:
            value = toLowerCase(value)
            is_premium: bool = str(ctx.author.id) in premium_user_list
            if value.isdecimal() is False:
                if await register_aivis_voice(value):
                    embed = discord.Embed(
                        title="**Register**",
                        description=f"該当のUUIDのAivis音声を登録しました。\n再度、/setvcを実行すると一覧に表示されます。",
                        color=discord.Colour.brand_green(),
                    )
                    await ctx.send_followup(embed=embed)
                    return
                embed = discord.Embed(
                    title="**Error**",
                    description=f"valueは数字なのだ",
                    color=discord.Colour.brand_red(),
                )
                print(f"**errorid**")
                await ctx.send_followup(embed=embed)
                return
            elif not await can_use_voice(value, ctx.author.id, ctx.guild_id):
                embed = discord.Embed(
                    title="**Error**",
                    description=f"この音声は[プレミアムプラン](https://lenlino.com/?page_id=2510)限定なのだ",
                    color=discord.Colour.brand_red(),
                )
                if 5000 > int(value) >= 4000:
                    embed.description = f"AquesTalk: {AQUES_FREE_NOTE}"
                print(f"**errorvoice**")
                await ctx.send_followup(embed=embed)
                return

            name = ""
            for speaker in voice_id_list:
                if name != "":
                    break
                for style in speaker["styles"]:
                    if str(style["id"]) == value:
                        name = f"{speaker['name']}({style['name']})"
                        break
            if name == "":
                embed = discord.Embed(
                    title="**Error**",
                    description=f"存在しないボイスidです。[こちら](https://lenlino.com/?page_id=2171)のボイス一覧を参照"
                                f"または</setvc:1083939849381359697>のみで実行することで選択方式で設定できます。",
                    color=discord.Colour.brand_red(),
                )
                print(f"**errorempyvoice**")
                await ctx.send_followup(embed=embed)
                return
            await setdatabase(ctx.author.id, "voiceid", value)
            embed = discord.Embed(
                title="**Changed Voice**",
                description=f"**{name}** id:{value}に変更したのだ",
                color=discord.Colour.brand_green(),
            )
            if 4000 > int(value) >= 3000:
                embed.description = f"**{name}** id:{value}に変更したのだ\n**A.I.VOICEは録音・配信での利用はできません**"
            elif 5000 > int(value) >= 4000:
                embed.description = f"**{name}** id:{value}に変更したのだ\n**AquesTalkは録音した音声を商用使用する場合、[使用ライセンス](https://store.a-quest.com/items/7413986)が必要です**"
                if is_premium is not True:
                    embed.description += f"\n{AQUES_FREE_NOTE}"
            elif int(value) not in free_voice_list and is_premium is not True and 1000 > int(value):
                embed.description = f"**{name}** id:{value}に変更したのだ\n(この音声は無料プランでは混雑時、ずんだもんに切り替わります)"
            await ctx.send_followup(embed=embed)
    elif key == "speed":
        if value is None:
            value = "100"
        if value.isdecimal() is False:
            embed = discord.Embed(
                title="**Error**",
                description=f"valueは数字なのだ",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return
        if int(value) < 50:
            embed = discord.Embed(
                title="**Error**",
                description=f"50以上の数字で設定できます。",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return
        await setdatabase(ctx.author.id, "speed", value)
        embed = discord.Embed(
            title="**Changed Speed**",
            description=f"読み上げ速度を {value} に変更したのだ",
            color=discord.Colour.brand_green(),
        )
        await ctx.send_followup(embed=embed)
    elif key == "pitch":
        if value is None:
            value = "0"
        try:
            int(value)
        except ValueError:
            embed = discord.Embed(
                title="**Error**",
                description=f"valueは数字なのだ",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return

        await setdatabase(ctx.author.id, "pitch", value)
        embed = discord.Embed(
            title="**Changed Speed**",
            description=f"読み上げピッチを {value} に変更したのだ",
            color=discord.Colour.brand_green(),
        )
        await ctx.send_followup(embed=embed)
    elif key == "premium_guild1" or key == "premium_guild2" or key == "premium_guild3":
        if str(ctx.author.id) not in premium_user_list:
            embed = discord.Embed(
                title="**Error**",
                description=f"[プレミアムプラン](https://lenlino.com/?page_id=2510)限定設定なのだ",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return
        before_guild_id = await getdatabase(ctx.author.id, key, "0")
        # premium_guild は char(20) なので空白でパディングされている
        before_id = str(before_guild_id if before_guild_id is not None else "0").strip()
        if str(value if value is not None else "").strip().lower() == "delete":
            if before_id in ("", "0"):
                embed = discord.Embed(
                    title="**Error**",
                    description=f"{key} には何も設定されていないのだ",
                    color=discord.Colour.brand_red(),
                )
            else:
                await setdatabase(before_id, "premium_user", "0", "guild")
                await setdatabase(str(ctx.author.id), key, "0")
                # プロセス内のプレミアム判定キャッシュからも消して即時反映させる(キーはint)
                if before_id.isdecimal():
                    remove_premium_guild_dict(int(before_id))
                before_guild = bot.get_guild(int(before_id)) if before_id.isdecimal() else None
                label = f"{before_guild.name} (id:{before_id})" if before_guild else f"id:{before_id}"
                embed = discord.Embed(
                    title="**Deleted Premium Guild**",
                    description=f"{key} の {label} のプレミアム設定を解除したのだ",
                    color=discord.Colour.brand_green(),
                )
            await ctx.send_followup(embed=embed)
            return
        if before_id != "0":
            await setdatabase(before_guild_id, "premium_user", "0", "guild")
        await setdatabase(str(ctx.author.id), key, str(ctx.guild.id))
        await setdatabase(str(ctx.guild.id), "premium_user", str(ctx.author.id), "guild")
        embed = discord.Embed(
            title="**Changed Premium Guild**",
            description=f"{key}　のサーバーを サーバーid({ctx.guild.id}) に設定したのだ",
            color=discord.Colour.brand_green(),
        )
        await ctx.send_followup(embed=embed)


async def _server_set_static_choices(ctx: discord.AutocompleteContext):
    setting_type = ctx.options["key"]
    bool_settings = ["reademoji", "readname", "readurl", "readjoinleave", "readsan", "joinnotice", "eew", "translate",
                     "autojoin", "readmention", "show-info", "skip_repeat_name", "queue_speedup", "readforward"]
    if setting_type in bool_settings:
        return ["off", "on"]
    elif setting_type == "lang":
        return ["ja", "ko"]
    elif setting_type == "mute-voice":
        # 提案: show/off に加えてボイス候補を /setvc と同様に表示（最大25件）
        query = str(ctx.value or "").lower()
        try:
            candidates = [c for c in voice_choices if query in str(c).lower()] if query else voice_choices
        except NameError:
            candidates = []
        # 先頭に show/off を配置し、Discord のオートコンプリート上限に収める
        base = ["show", "off"]
        limit = 25
        remain = max(0, limit - len(base))
        return base + candidates[:remain]
    elif setting_type in ("join_text", "leave_text"):
        # 自由入力の項目。既定文(&name が名前に置換される)と、既定に戻す off を候補に出す
        default_text = "&nameが入室したのだ、" if setting_type == "join_text" else "&nameが退出したのだ、"
        return [default_text, "off"]
    elif setting_type == "text_limit":
        return []
    else:
        return ["off"]


async def _current_setting_choice(ctx: discord.AutocompleteContext):
    """候補の先頭に出す「現在の設定」。対象外の key や取得失敗なら None。"""
    entry = server_set_meta.SETTING_COLUMNS.get(ctx.options.get("key"))
    guild_id = getattr(ctx.interaction, "guild_id", None)
    if entry is None or guild_id is None:
        return None
    column, default = entry
    try:
        current = await getdatabase(guild_id, column, default, "guild")
    except Exception as e:
        logger.warning(f"server-set の現在値取得に失敗 ({column}): {e}")
        return None
    value = server_set_meta.format_setting_value(current)
    # OptionChoice の value は100文字まで。切り詰めると別の値を設定してしまうので出さない
    if len(value) > 100:
        return None
    return discord.OptionChoice(name=f"現在の設定: {value}"[:100], value=value)


async def get_server_set_value(ctx: discord.AutocompleteContext):
    choices = await _server_set_static_choices(ctx)
    # 何か入力されている間は従来どおりの候補を返す
    if ctx.value:
        return choices
    current = await _current_setting_choice(ctx)
    if current is None:
        return choices
    return [current] + server_set_meta.drop_value(choices, current.value)


@bot.slash_command(description="サーバーの色々な設定なのだ", name="server-set",
                   default_member_permissions=discord.Permissions.manage_guild)
@discord.commands.default_permissions(manage_messages=True)
async def server_set(ctx, key: discord.Option(str, choices=[
    discord.OptionChoice(name="自動接続(autojoin)", value="autojoin"),
    discord.OptionChoice(name="絵文字の読み上げ(reademoji)", value="reademoji"),
    discord.OptionChoice(name="名前の読み上げ(readname)", value="readname"),
    discord.OptionChoice(name="連投時の名前読み上げスキップ(skip_repeat_name)", value="skip_repeat_name"),
    discord.OptionChoice(name="キュー連動速度アップ(queue_speedup)", value="queue_speedup"),
    discord.OptionChoice(name="URLの読み上げ(readurl)", value="readurl"),
    discord.OptionChoice(name="入退室の読み上げ(readjoinleave)", value="readjoinleave"),
    discord.OptionChoice(name="言語(lang)", value="lang"),
    discord.OptionChoice(name="さん付け(readsan)", value="readsan"),
    discord.OptionChoice(name="参加退出表示(joinnotice)", value="joinnotice"),
    discord.OptionChoice(name="緊急地震速報通知(eew)", value="eew"),
    discord.OptionChoice(name="転送メッセージの読み上げ(readforward)", value="readforward"),
    discord.OptionChoice(name="入室読み上げ文(join_text)", value="join_text"),
    discord.OptionChoice(name="退出読み上げ文(leave_text)", value="leave_text"),
    discord.OptionChoice(name="翻訳(translate)", value="translate"),
    discord.OptionChoice(name="メンションの読み上げ(readmention)", value="readmention"),
    discord.OptionChoice(name="ボイスミュート(mutevoice)", value="mute-voice"),
    discord.OptionChoice(name="読み上げ文字数上限(text_limit)", value="text_limit"),
    discord.OptionChoice(name="サーバー情報(show-info)", value="show-info")], description="設定項目"),
                     value: discord.Option(str, description="設定値", required=False,
                                           autocomplete=get_server_set_value), ):
    await ctx.defer()
    guild_id = ctx.guild_id
    if key == "autojoin":
        text_channel_id = ctx.channel_id
        if value == "off":
            # Turn off all autojoin settings
            await update_guild_setting(ctx.guild.id, "text_channel_id", 1)
            await update_guild_setting(ctx.guild.id, "voice_channel_id", 1)
            await update_guild_setting(ctx.guild.id, "voice_channel_ids", [])
            await update_guild_setting(ctx.guild.id, "text_channel_ids", [])
            embed = discord.Embed(
                title="Changed AutoJoin",
                description="自動接続を削除しました。",
                color=discord.Colour.brand_green()
            )
            await ctx.send_followup(embed=embed)
            return
        if ctx.author.voice is None:
            embed = discord.Embed(
                title="Error",
                description="対象のボイスチャットに接続してから実行してください。",
                color=discord.Colour.brand_red()
            )
            await ctx.send_followup(embed=embed)
            return
        voice_channel_id = ctx.author.voice.channel.id
        # Append to list-based settings for multi-autojoin; keep legacy single values for backward compatibility
        try:
            current = await get_guild_setting(ctx.guild.id)
        except Exception:
            current = {}
        vc_list = current.get("voice_channel_ids") or []
        tc_list = current.get("text_channel_ids") or []
        # ensure ints and uniqueness while keeping paired order
        try:
            vc_list = [int(x) for x in vc_list]
            tc_list = [int(x) for x in tc_list]
        except Exception:
            vc_list, tc_list = [], []
        if int(voice_channel_id) in vc_list:
            idx = vc_list.index(int(voice_channel_id))
            # update paired text channel id
            if idx < len(tc_list):
                tc_list[idx] = int(text_channel_id)
            else:
                # align lengths
                while len(tc_list) < len(vc_list):
                    tc_list.append(current.get("text_channel_id", text_channel_id))
                tc_list[idx] = int(text_channel_id)
        else:
            vc_list.append(int(voice_channel_id))
            tc_list.append(int(text_channel_id))
        await update_guild_setting(ctx.guild.id, "voice_channel_ids", vc_list)
        await update_guild_setting(ctx.guild.id, "text_channel_ids", tc_list)
        # Keep single fields for backward compatibility (most recent set)
        await update_guild_setting(ctx.guild.id, "text_channel_id", text_channel_id)
        await update_guild_setting(ctx.guild.id, "voice_channel_id", voice_channel_id)
        embed = discord.Embed(
            title="Changed AutoJoin",
            description="現在の接続している音声チャンネル、テキストチャンネルで設定したのだ。(OFFにする際はoffをvalueに設定して実行してください。)",
            color=discord.Colour.brand_green()
        )
        await ctx.send_followup(embed=embed)
    elif key == "reademoji":
        embed = discord.Embed(
            title="Changed ReadEmoji",
            description="絵文字",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "絵文字の読み上げをオンにしました（デフォルト)"
            await setdatabase(ctx.guild.id, "is_reademoji", True, "guild")
        elif value == "off":
            embed.description = "絵文字の読み上げをオフにしました。"
            await setdatabase(ctx.guild.id, "is_reademoji", False, "guild")
        elif value == "on":
            embed.description = "絵文字の読み上げをオンにしました。"
            await setdatabase(ctx.guild.id, "is_reademoji", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "readname":
        embed = discord.Embed(
            title="Changed ReadName",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "名前の読み上げをオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_readname", True, "guild")
        elif value == "off":
            embed.description = "名前の読み上げをオフにしました。"
            await setdatabase(ctx.guild.id, "is_readname", False, "guild")
        elif value == "on":
            embed.description = "名前の読み上げをオンにしました。"
            await setdatabase(ctx.guild.id, "is_readname", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "skip_repeat_name":
        embed = discord.Embed(
            title="Changed SkipRepeatName",
            description="連投時の名前スキップ",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "連投時の名前読み上げスキップをオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_skip_repeat_name", True, "guild")
        elif value == "off":
            embed.description = "連投時の名前読み上げスキップをオフにしました。"
            await setdatabase(ctx.guild.id, "is_skip_repeat_name", False, "guild")
        elif value == "on":
            embed.description = "連投時の名前読み上げスキップをオンにしました。"
            await setdatabase(ctx.guild.id, "is_skip_repeat_name", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "queue_speedup":
        embed = discord.Embed(
            title="Changed QueueSpeedup",
            description="キュー連動速度アップ",
            color=discord.Colour.brand_green()
        )
        if value is None or value == "on":
            embed.description = "キューが5件以上溜まった際の読み上げ速度アップをオンにしました（デフォルト、最大300）"
            await setdatabase(ctx.guild.id, "is_queue_speedup", True, "guild")
        elif value == "off":
            embed.description = "キュー連動速度アップをオフにしました。"
            await setdatabase(ctx.guild.id, "is_queue_speedup", False, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "readurl":
        embed = discord.Embed(
            title="Changed ReadName",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "URLの読み上げをオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_readurl", True, "guild")
        elif value == "off":
            embed.description = "URLの読み上げをオフにしました。"
            await setdatabase(ctx.guild.id, "is_readurl", False, "guild")
        elif value == "on":
            embed.description = "URLの読み上げをオンにしました。"
            await setdatabase(ctx.guild.id, "is_readurl", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "readjoinleave":
        embed = discord.Embed(
            title="Changed ReadJoinLeave",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "入退室の読み上げをオフにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_readjoin", False, "guild")
        elif value == "off":
            embed.description = "入退室の読み上げをオフにしました。"
            await setdatabase(ctx.guild.id, "is_readjoin", False, "guild")
        elif value == "on":
            embed.description = "入退室の読み上げをオンにしました。"
            await setdatabase(ctx.guild.id, "is_readjoin", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "lang":
        embed = discord.Embed(
            title="Changed Lang",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "言語をjaにしました（デフォルト）(日本語:ja,　한국어:OFF)"
            await setdatabase(ctx.guild.id, "lang", "ja", "guild")
        elif value == "ja":
            embed.description = "言語をjaにしました"
            await setdatabase(ctx.guild.id, "lang", "ja", "guild")
        elif value == "ko":
            embed.description = "言語をkoにしました。"
            await setdatabase(ctx.guild.id, "lang", "ko", "guild")
        else:
            embed.title = "Error"
            embed.description = "言語をvalueに指定してください。(日本語:ja,　한국어:OFF)"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "readsan":
        embed = discord.Embed(
            title="Changed readsan",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "さん付けをオフにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_readsan", False, "guild")
        elif value == "off":
            embed.description = "さん付けをオフにしました"
            await setdatabase(ctx.guild.id, "is_readsan", False, "guild")
        elif value == "on":
            embed.description = "さん付けをオンにしました"
            await setdatabase(ctx.guild.id, "is_readsan", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "joinnotice":
        embed = discord.Embed(
            title="Changed readsan",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "参加退出表示をオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_joinnotice", True, "guild")
        elif value == "off":
            embed.description = "参加退出表示をオフにしました"
            await setdatabase(ctx.guild.id, "is_joinnotice", False, "guild")
        elif value == "on":
            embed.description = "参加退出表示をオンにしました"
            await setdatabase(ctx.guild.id, "is_joinnotice", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "translate":
        embed = discord.Embed(
            title="Changed translate",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "自動翻訳をオフにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_translate", False, "guild")
        elif value == "off":
            embed.description = "自動翻訳をオフにしました"
            await setdatabase(ctx.guild.id, "is_translate", False, "guild")
        elif value == "on":
            embed.description = "自動翻訳をオンにしました"
            await setdatabase(ctx.guild.id, "is_translate", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "eew":
        embed = discord.Embed(
            title="Changed eew",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "緊急地震速報通知をオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_eew", True, "guild")
        elif value == "off":
            embed.description = "緊急地震速報通知をオフにしました"
            await setdatabase(ctx.guild.id, "is_eew", False, "guild")
        elif value == "on":
            embed.description = "緊急地震速報通知をオンにしました"
            await setdatabase(ctx.guild.id, "is_eew", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "readforward":
        embed = discord.Embed(
            title="Changed readforward",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "転送メッセージの読み上げをオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_readforward", True, "guild")
        elif value == "off":
            embed.description = "転送メッセージの読み上げをオフにしました"
            await setdatabase(ctx.guild.id, "is_readforward", False, "guild")
        elif value == "on":
            embed.description = "転送メッセージの読み上げをオンにしました"
            await setdatabase(ctx.guild.id, "is_readforward", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key in ("join_text", "leave_text"):
        label = "入室" if key == "join_text" else "退出"
        default_text = "&nameが入室したのだ、" if key == "join_text" else "&nameが退出したのだ、"
        embed = discord.Embed(
            title=f"Changed {key}",
            color=discord.Colour.brand_green()
        )
        if value is None:
            current = await getdatabase(ctx.guild.id, key, default_text, "guild")
            embed.description = f"現在の{label}読み上げ文: 「{current}」\n\n変更するには value に文章を指定してください（名前は &name で差し込めます）。off でデフォルトに戻します。"
        elif value == "off":
            await setdatabase(ctx.guild.id, key, None, "guild")
            embed.description = f"{label}読み上げ文をデフォルト（「{default_text}」）に戻しました。"
        else:
            await setdatabase(ctx.guild.id, key, value, "guild")
            embed.description = f"{label}読み上げ文を「{value}」に設定しました。"
        await ctx.send_followup(embed=embed)
    elif key == "mute-voice":
        # サーバー内で使用禁止にするボイスIDの設定
        embed = discord.Embed(
            title="Changed mute-voice",
            color=discord.Colour.brand_green()
        )
        # 現在の設定を取得（リスト）
        mute_list = await getdatabase(ctx.guild.id, "mute_voice", [], "guild")
        if mute_list is None:
            mute_list = []
        # show: 一覧表示
        if value is None or value == "show":
            if len(mute_list) == 0:
                embed.description = "登録されているミュートボイスはありません。"
            else:
                embed.description = "ミュート中のボイスID一覧: " + ", ".join([str(v) for v in mute_list])
            await ctx.send_followup(embed=embed)
            return
        # off: クリア
        if value == "off":
            await setdatabase(ctx.guild.id, "mute_voice", [], "guild")
            embed.description = "ミュートボイスの設定をクリアしました。"
            await ctx.send_followup(embed=embed)
            return
        # 追加: 候補のラベル（... id:123 を含む）や数値のどちらでも許可
        voice_str = str(value).strip()
        voice_int = None
        if voice_str.isdecimal():
            voice_int = int(voice_str)
        else:
            m = re.search(r"\bid\s*:\s*(\d+)", voice_str)
            if m:
                voice_int = int(m.group(1))
        if voice_int is None:
            embed.title = "Error"
            embed.color = discord.Colour.brand_red()
            embed.description = "value には voiceid（数値）、off、または show を指定してください。"
            await ctx.send_followup(embed=embed)
            return
        if voice_int not in mute_list:
            mute_list.append(voice_int)
            await setdatabase(ctx.guild.id, "mute_voice", mute_list, "guild")
        # 名前解決（任意）
        name = None
        try:
            for speaker in voice_id_list:
                for style in speaker.get("styles", []):
                    if int(style.get("id")) == voice_int:
                        name = f"{speaker.get('name')}({style.get('name')})"
                        raise StopIteration
        except StopIteration:
            pass
        if name:
            embed.description = f"ボイス {name} (id:{voice_int}) をミュートに追加しました。"
        else:
            embed.description = f"ボイス id:{voice_int} をミュートに追加しました。"
        await ctx.send_followup(embed=embed)
    elif key == "readmention":
        embed = discord.Embed(
            title="Changed readmention",
            description="名前",
            color=discord.Colour.brand_green()
        )
        if value is None:
            embed.description = "メンションの読み上げをオンにしました（デフォルト）"
            await setdatabase(ctx.guild.id, "is_readmention", True, "guild")
        elif value == "off":
            embed.description = "メンションの読み上げをオフにしました"
            await setdatabase(ctx.guild.id, "is_readmention", False, "guild")
        elif value == "on":
            embed.description = "メンションの読み上げをオンにしました"
            await setdatabase(ctx.guild.id, "is_readmention", True, "guild")
        else:
            embed.title = "Error"
            embed.description = "on/offをvalueに指定してください。"
            embed.color = discord.Colour.brand_red()
        await ctx.send_followup(embed=embed)
    elif key == "text_limit":
        embed = discord.Embed(
            title="Changed Text Limit",
            color=discord.Colour.brand_green()
        )
        if value is None or not value.isdecimal():
            value = 100

        await setdatabase(ctx.guild.id, "text_limit", value, "guild")
        embed.description = f"読み上げ文字数上限を {value} 文字に設定しました。\n(プランの上限を超える場合は、プランの上限が優先されます)"
        await ctx.send_followup(embed=embed)
    elif key == "show-info":
        embed = discord.Embed(
            title="Server Info",
            color=discord.Colour.brand_green()
        )
        plan = "無料"
        if await is_premium_check(ctx.guild.id, 1000):
            plan = "Premium (1000)"
        elif await is_premium_check(ctx.guild.id, 500):
            plan = "Premium (500)"
        elif await is_premium_check(ctx.guild.id, 300):
            plan = "Premium (300)"
        elif await is_premium_check(ctx.guild.id, 100):
            plan = "Premium (100)"
        embed.add_field(name="Plan", value=plan)
        premium_user_id = await getdatabase(ctx.guild.id, "premium_user", "0", "guild")
        if premium_user_id != "0":
            try:
                user = await bot.fetch_user(int(premium_user_id))
                embed.add_field(name="Premium User", value=user.mention)
            except (discord.NotFound, ValueError):
                embed.add_field(name="Premium User", value="Unknown User")
        else:
            embed.add_field(name="Premium User", value="None")
        await ctx.send_followup(embed=embed)


def vc_choice_filter(ctx: AutocompleteContext, item) -> bool:
    item = getattr(item, "name", item)
    return str(ctx.value or "").lower() in str(item).lower()


async def voice_autocomplete(ctx: AutocompleteContext):
    try:
        # voiceid は char(4) なので空白パディングを除いてから照合する
        current_voiceid = await _get_user_setting(ctx, "voiceid", "3")
        current_name = _voice_name_by_id(current_voiceid)

        search_value = str(ctx.value or "").lower()
        choices = []

        # ctx.value は未入力でも空文字で来る。target_user 指定時は本人の設定と別物なので出さない
        if current_name and not ctx.value and not ctx.options.get("target_user"):
            choices.append(OptionChoice(name=f"現在の設定: {current_name}", value=f"id:{current_voiceid}"))

        for choice in voice_choices:
            choice_str = str(getattr(choice, "name", choice))
            if search_value in choice_str.lower():
                if len(choices) < 25:
                    choices.append(choice)
                else:
                    break

        return choices[:25]
    except Exception as e:
        print(f"Autocomplete error: {e}")
        return [choice for choice in voice_choices if vc_choice_filter(ctx, choice)][:25]


async def _setvc_number_autocomplete(ctx: AutocompleteContext, column, default):
    """/setvc の speed / pitch。未入力のときだけ現在値と既定値を出す。"""
    if ctx.value not in (None, ""):
        return []
    # target_user 指定時はサーバー個別設定が対象で、本人の値とは別物なので出さない
    if ctx.options.get("target_user"):
        return []
    try:
        current = int(await _get_user_setting(ctx, column, default))
    except (TypeError, ValueError):
        return []
    choices = [OptionChoice(name=f"現在の設定: {current}", value=current)]
    if current != int(default):
        choices.append(OptionChoice(name=f"既定値: {default}", value=int(default)))
    return choices


async def speed_autocomplete(ctx: AutocompleteContext):
    return await _setvc_number_autocomplete(ctx, "speed", "100")


async def pitch_autocomplete(ctx: AutocompleteContext):
    return await _setvc_number_autocomplete(ctx, "pitch", "0")


@bot.slash_command(description="自分の声を変更できるのだ")
async def setvc(ctx, voiceid: discord.Option(required=False, input_type=str,
                                             description="指定しない場合は一覧が表示されます",
                                             autocomplete=voice_autocomplete),
                speed: discord.Option(required=False, input_type=int, description="速度",
                                      autocomplete=speed_autocomplete),
                pitch: discord.Option(required=False, input_type=int, description="ピッチ",
                                      autocomplete=pitch_autocomplete),
                target_user: discord.Option(discord.Member, required=False,
                                            description="対象メンバー(指定時はこのサーバー内限定で上書き)")):
    await ctx.defer()
    if target_user is not None:
        if not ctx.author.guild_permissions.manage_messages:
            embed = discord.Embed(title="**Error**",
                                  description="target_userを指定するにはmanage_messages権限が必要です。",
                                  color=discord.Colour.brand_red())
            await ctx.send_followup(embed=embed)
            return
        current = await getdatabase(ctx.guild.id, "member_voices", {}, "guild") or {}
        if not isinstance(current, dict):
            current = {}
        voice_val = str(voiceid or "").strip() if voiceid is not None else None
        if voice_val is not None and voice_val.lower() == "off":
            current.pop(str(target_user.id), None)
            await setdatabase(ctx.guild.id, "member_voices", current, "guild")
            embed = discord.Embed(title="Cleared Member Override",
                                  description=f"{target_user.display_name} のサーバー個別設定を解除したのだ",
                                  color=discord.Colour.brand_green())
            await ctx.send_followup(embed=embed)
            return
        if voiceid is None and speed is None and pitch is None:
            embed = discord.Embed(title="**Error**",
                                  description="voiceid / speed / pitch のいずれかを指定してください(解除はvoiceid=off)",
                                  color=discord.Colour.brand_red())
            await ctx.send_followup(embed=embed)
            return
        existing = current.get(str(target_user.id))
        if isinstance(existing, str):
            entry = {"voice": existing}
        elif isinstance(existing, dict):
            entry = dict(existing)
        else:
            entry = {}
        desc_lines = []
        if voice_val is not None and voice_val != "":
            m = re.search(r"\bid\s*:\s*(.+)$", voice_val)
            if m and m.group(1).isdecimal():
                voice_val = m.group(1)
            if not voice_val.isdecimal():
                embed = discord.Embed(title="**Error**",
                                      description="voiceidは数字で指定してください(解除はoff)",
                                      color=discord.Colour.brand_red())
                await ctx.send_followup(embed=embed)
                return
            name = ""
            for speaker in voice_id_list:
                if name:
                    break
                for style in speaker["styles"]:
                    if str(style["id"]) == voice_val:
                        name = f"{speaker['name']}({style['name']})"
                        break
            if not name:
                embed = discord.Embed(title="**Error**", description="存在しないボイスidです",
                                      color=discord.Colour.brand_red())
                await ctx.send_followup(embed=embed)
                return
            if not await can_use_voice(voice_val, target_user.id, ctx.guild_id):
                embed = discord.Embed(title="**Error**",
                                      description="この音声は対象メンバーが[プレミアムプラン](https://lenlino.com/?page_id=2510)の場合のみ設定できます。",
                                      color=discord.Colour.brand_red())
                await ctx.send_followup(embed=embed)
                return
            entry["voice"] = voice_val
            desc_lines.append(f"ボイス: {name} (id: {voice_val})")
        if speed is not None:
            if int(speed) < 50:
                embed = discord.Embed(title="**Error**",
                                      description="speedは50以上の数字で指定してください",
                                      color=discord.Colour.brand_red())
                await ctx.send_followup(embed=embed)
                return
            entry["speed"] = int(speed)
            desc_lines.append(f"速度: {int(speed)}")
        if pitch is not None:
            entry["pitch"] = max(-100, min(100, int(pitch)))
            desc_lines.append(f"ピッチ: {entry['pitch']}")
        current[str(target_user.id)] = entry
        await setdatabase(ctx.guild.id, "member_voices", current, "guild")
        embed = discord.Embed(title="Change Member Override Voice",
                              description=f"{target_user.display_name} のサーバー内設定を変更したのだ\n" + "\n".join(desc_lines),
                              color=discord.Colour.brand_green())
        await ctx.send_followup(embed=embed)
        return
    if (voiceid is None):
        if speed is None and pitch is None:
            # char(n) の空白パディングを除いてから表示・照合する
            current_voiceid = str(await getdatabase(ctx.author.id, "voiceid", "3") or "3").strip()
            current_speed = str(await getdatabase(ctx.author.id, "speed", "100") or "100").strip()
            current_pitch = str(await getdatabase(ctx.author.id, "pitch", "0") or "0").strip()
            current_name = _voice_name_by_id(current_voiceid)
            test_pages = []
            for i in range(-(-len(voice_id_list) // 25)):
                if i == 0:
                    name = "VOICEVOX:ずんだもん"
                else:
                    name = voice_id_list[i * 25]["name"]
                test_pages.append(pages.Page(content=f"**現在の設定:**\nボイス: {current_name} (ID: {current_voiceid})\n速度: {current_speed} / ピッチ: {current_pitch}\n\nボイス・スタイルを選択してください。",
                                             custom_view=HogeList(name=name, start=i * 25, end=((i + 1) * 25), user_id=ctx.author.id)))
            paginator = pages.Paginator(pages=test_pages)
            await paginator.respond(ctx.interaction)
            return
        else:
            voiceid = str(await getdatabase(ctx.author.id, "voiceid", "3") or "3").strip()

    is_premium = str(ctx.author.id) in premium_user_list

    voiceid = voiceid

    if voiceid.isdecimal() is False:
        if await register_aivis_voice(voiceid):
            embed = discord.Embed(
                title="**Register**",
                description=f"該当のUUIDのAivis音声を登録しました。\n再度、/setvcを実行すると一覧に表示されます。",
                color=discord.Colour.brand_green(),
            )
            await ctx.send_followup(embed=embed)
            return
        m = re.search(r"\bid\s*:\s*(.+)$", voiceid)
        if not m or not m.group(1).isdecimal():
            embed = discord.Embed(
                title="**Error**",
                description=f"idは数字なのだ",
                color=discord.Colour.brand_red(),
            )
            print(f"**errorid**")
            await ctx.send_followup(embed=embed)
            return
        voiceid = m.group(1)



    if not await can_use_voice(voiceid, ctx.author.id, ctx.guild_id):
        embed = discord.Embed(
            title="**Error**",
            description=f"この音声は[プレミアムプラン](https://lenlino.com/?page_id=2510)限定です。",
            color=discord.Colour.brand_red(),
        )
        if 5000 > int(voiceid) >= 4000:
            embed.description = f"AquesTalk: {AQUES_FREE_NOTE}"
        print(f"**errorvoice**")
        await ctx.send_followup(embed=embed)
        return

    name = ""
    for speaker in voice_id_list:
        if name != "":
            break
        for style in speaker["styles"]:
            if str(style["id"]) == voiceid:
                name = f"{speaker['name']}({style['name']})"
                break
    if name == "":
        embed = discord.Embed(
            title="**Error**",
            description=f"存在しないボイスidです。[こちら](https://lenlino.com/?page_id=2171)のボイス一覧を参照"
                        f"または</setvc:1083939849381359697>のみで実行することで選択方式で設定できます。",
            color=discord.Colour.brand_red(),
        )
        print(f"**errorempyvoice**")
        await ctx.send_followup(embed=embed)
        return
    await setdatabase(ctx.author.id, "voiceid", voiceid)
    embed = discord.Embed(
        title="**Changed voice**",
        description=f"**{name}** id:{voiceid}に変更したのだ",
        color=discord.Colour.brand_green(),
    )
    if 4000 > int(voiceid) >= 3000:
        embed.description = f"**{name}** id:{voiceid}に変更したのだ\n**A.I.VOICEは録音・配信での利用はできません**"
    elif 5000 > int(voiceid) >= 4000:
        embed.description = f"**{name}** id:{voiceid}に変更したのだ\n**AquesTalkは録音した音声を商用使用する場合、[使用ライセンス](https://store.a-quest.com/items/7413986)が必要です**"
        if is_premium is not True:
            embed.description += f"\n{AQUES_FREE_NOTE}"
    elif int(voiceid) not in free_voice_list and is_premium is not True and 1000 > int(voiceid):
        embed.description = f"**{name}** id:{voiceid}に変更したのだ\n(この音声は無料プランでは混雑時、ずんだもんに切り替わります．[プレミアムプラン](https://lenlino.com/?page_id=2510))"
    #print(f"**{name}**")
    if speed is not None:
        # input_type=int なので int で渡ってくる。文字列前提の判定はできない
        try:
            speed = int(speed)
        except (TypeError, ValueError):
            embed = discord.Embed(
                title="**Error**",
                description=f"speedは数字なのだ",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return
        if int(speed) < 50:
            embed = discord.Embed(
                title="**Error**",
                description=f"speedは50以上の数字で設定できます。",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return
        await setdatabase(ctx.author.id, "speed", str(speed))
        embed.description += f"\n読み上げ速度を {speed} に変更したのだ"
    if pitch is not None:
        try:
            pitch = int(pitch)
        except (TypeError, ValueError):
            embed = discord.Embed(
                title="**Error**",
                description=f"valueは数字なのだ",
                color=discord.Colour.brand_red(),
            )
            await ctx.send_followup(embed=embed)
            return

        await setdatabase(ctx.author.id, "pitch", str(pitch))
        embed.description += f"\n読み上げピッチを {pitch} に変更したのだ"
    await ctx.send_followup(embed=embed)

async def register_aivis_voice(model_id: str):
    if len(model_id) != 36:
        return False
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f'http://{aivis_host}/register?model_uuid={model_id}',
                timeout=10
            ) as response:
                if response.status != 200:
                    return False
                await init_voice_list()
                return True
    except Exception as e:
        return False



            # @bot.slash_command(description="自分の名前の読み方を変更できるのだ", guild_ids=ManagerGuilds)
async def setname(ctx, name: discord.Option(input_type=str, description="自分の名前の読み方")):
    if len(name) > 15:
        embed = discord.Embed(
            title="**Error**",
            description=f"16文字以上の設定はできません",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    await setdatabase(ctx.author.id, "readname", name)


@bot.slash_command(description="ユーザーをプレミアム登録するのだ(modonly)", guild_ids=ManagerGuilds)
async def activate(ctx):
    embed = discord.Embed(
        title="Activate",
        description=f"Activateボタンを押してプランのアクティベートを行えます",
        color=discord.Colour.gold(),
    )
    await ctx.respond(embed=embed, view=ActivateButtonView())


@bot.slash_command(description="ユーザーをプレミアム登録するのだ(modonly)", guild_ids=ManagerGuilds, name="stop")
async def stop_bot(ctx, message: discord.Option(input_type=str, description="カスタムメッセージ",
                                                default=None)):
    await ctx.defer()
    await request_cluster_stop(message)
    await ctx.send_followup("送信しました。")
    # stop() の中で bot.close() と sys.exit() まで行う。自クラスタは最後に落とす。
    await stop(message)


@bot.slash_command(description="コグをリロードするのだ(modonly)", guild_ids=ManagerGuilds, name="reload")
async def reload_cog(ctx, cog_name: discord.Option(input_type=str, description="リロードするコグ名（例: commands.MainCog）", default="all")):
    await ctx.defer()

    if cog_name == "all":
        # すべてのコグをリロード
        reloaded = []
        failed = []
        for ext in list(bot.extensions.keys()):
            try:
                bot.reload_extension(ext)
                reloaded.append(ext)
            except Exception as e:
                failed.append(f"{ext}: {str(e)}")

        embed = discord.Embed(
            title="コグリロード完了",
            description=f"リロード成功: {len(reloaded)}個\nリロード失敗: {len(failed)}個",
            color=discord.Colour.green() if not failed else discord.Colour.orange(),
        )
        if reloaded:
            embed.add_field(name="成功", value="\n".join(reloaded), inline=False)
        if failed:
            embed.add_field(name="失敗", value="\n".join(failed), inline=False)
    else:
        # 特定のコグをリロード
        try:
            bot.reload_extension(cog_name)
            embed = discord.Embed(
                title="コグリロード完了",
                description=f"{cog_name} をリロードしました",
                color=discord.Colour.green(),
            )
        except Exception as e:
            embed = discord.Embed(
                title="エラー",
                description=f"{cog_name} のリロードに失敗しました: {str(e)}",
                color=discord.Colour.red(),
            )

    await ctx.send_followup(embed=embed)


@bot.slash_command(description="WebSocket接続を維持したまま再起動するのだ(modonly)", guild_ids=ManagerGuilds, name="restart")
async def restart_bot(ctx, message: discord.Option(input_type=str, description="カスタムメッセージ",
                                                default=None)):
    await ctx.defer()
    embed = discord.Embed(
        title="再起動開始",
        description="Discord WebSocket接続を維持したまま再起動します...",
        color=discord.Colour.orange(),
    )
    await ctx.send_followup(embed=embed)

    try:
        await restart(message)
        embed = discord.Embed(
            title="再起動完了",
            description="再起動が完了しました。すべてのシステムが再初期化されました。",
            color=discord.Colour.green(),
        )
        await ctx.channel.send(embed=embed)
    except Exception as e:
        embed = discord.Embed(
            title="エラー",
            description=f"再起動中にエラーが発生しました: {str(e)}",
            color=discord.Colour.red(),
        )
        await ctx.channel.send(embed=embed)
        logger.error(f"再起動エラー: {e}", exc_info=True)


async def broadcast(channels, embed, concurrency=50):
    sem = asyncio.Semaphore(concurrency)
    async def _send(ch):
        async with sem:
            try:
                await ch.send(embed=embed)
            except:
                pass
    await asyncio.gather(*[_send(ch) for ch in channels])


async def stop(message=None):
    if message is None:
        message = "ずんだもんの完全再起動を行います。数分程度ご利用いただけません。"
    embed = discord.Embed(
        title="Notice",
        description=message,
        color=discord.Colour.red(),
    )
    logger.warn(f"停止中... {message}")
    try:
        await save_join_list()
    except Exception as e:
        logger.error(f"参加リストの保存に失敗: {e!r}")
    channels = []
    for server_id, text_ch_id in vclist.copy().items():
        guild = bot.get_guild(server_id)
        if guild is None or guild.voice_client is None:
            continue
        ch = guild.get_channel(text_ch_id)
        if ch:
            channels.append(ch)
    await broadcast(channels, embed)
    await bot.close()
    sys.exit()


async def request_cluster_stop(message=None):
    """全クラスタに停止シグナルを書き込む。単一プロセス構成では何もしない。"""
    if CLUSTER_COUNT <= 1:
        return
    path = cluster_signal.signal_path(os.path.dirname(os.path.abspath(__file__)))
    try:
        with open(path, "wt", encoding="utf-8") as f:
            json.dump(cluster_signal.build_signal(message, CLUSTER_ID), f, ensure_ascii=False)
        logger.warning(f"全クラスタへ停止シグナルを送信しました: {path}")
    except OSError as e:
        logger.error(f"停止シグナルの書き込みに失敗: {e}")


async def restart(message=None):
    """Discord WebSocket接続を維持したまま、その他すべてを再初期化"""
    if message is None:
        message = "ずんだもんの再起動を行います。数分程度ご利用いただけません。"
    embed = discord.Embed(
        title="Notice",
        description=message,
        color=discord.Colour.orange(),
    )
    logger.warn(f"再起動中... {message}")

    # 1. 参加リストを保存
    await save_join_list()

    # 2. すべてのサーバーに通知を並行送信
    channels = []
    for server_id, text_ch_id in bot.vclist.copy().items():
        guild = bot.get_guild(server_id)
        if guild is None:
            continue
        text_channel = guild.get_channel(text_ch_id)
        if text_channel:
            channels.append(text_channel)
    await broadcast(channels, embed)

    # 3. すべてのボイスチャンネルから切断
    for guild in bot.guilds:
        if guild.voice_client:
            try:
                await guild.voice_client.disconnect(force=True)
            except Exception as e:
                logger.error(f"ボイス切断エラー: {e}")

    # 4. タスクループを停止
    try:
        if status_update_loop.is_running():
            status_update_loop.cancel()
        if dict_and_cache_loop.is_running():
            dict_and_cache_loop.cancel()
        if save_join_list_task.is_running():
            save_join_list_task.cancel()
        if premium_user_check_loop.is_running():
            premium_user_check_loop.cancel()
        if auto_restart.is_running():
            auto_restart.stop()
        logger.info("タスクループを停止しました")
    except Exception as e:
        logger.error(f"タスクループ停止エラー: {e}")

    # 5. Lavalink接続を切断
    try:
        if hasattr(bot, 'lavalink'):
            await bot.lavalink.disconnect()
            logger.info("Lavalink接続を切断しました")
    except Exception as e:
        logger.error(f"Lavalink切断エラー: {e}")

    # 6. HTTPコネクタを閉じる
    try:
        if bot.default_conn:
            await bot.default_conn.close()
        if bot.default_gpu_conn:
            await bot.default_gpu_conn.close()
        if bot.premium_conn:
            await bot.premium_conn.close()
        logger.info("HTTPコネクタを閉じました")
    except Exception as e:
        logger.error(f"HTTPコネクタクローズエラー: {e}")

    # 7. データベース接続を閉じる
    try:
        if bot.pool:
            await bot.pool.close()
            logger.info("データベース接続を閉じました")
    except Exception as e:
        logger.error(f"データベースクローズエラー: {e}")

    # 8. グローバル状態をクリア（一部のみ）
    bot.vclist.clear()
    bot.generating_guild_set.clear()
    bot.generating_guilds.clear()
    bot.yomiage_queue.clear()

    logger.info("再初期化を開始します...")

    # 9. init_loop()を再実行して再初期化
    try:
        # init_loop()の内容を直接実行（@tasks.loopデコレータを避けるため）
        await reinitialize()
    except Exception as e:
        logger.error(f"再初期化エラー: {e}")
        raise


async def reinitialize():
    """再初期化処理（init_loop()の内容を実行）"""
    # HTTPコネクタ初期化
    bot.default_conn = aiohttp.TCPConnector(limit=20, limit_per_host=5)
    bot.default_gpu_conn = aiohttp.TCPConnector(limit=20, limit_per_host=5)
    bot.premium_conn = aiohttp.TCPConnector(limit=20, limit_per_host=5)

    # データベース接続
    bot.pool = await get_connection()
    await initdatabase()
    await init_voice_list()

    # タスクループを再開
    if not status_update_loop.is_running():
        status_update_loop.start()
    if not dict_and_cache_loop.is_running():
        dict_and_cache_loop.start()

    # ビューとタスクを再登録
    bot.add_view(ActivateButtonView())
    bot.loop.create_task(connect_nodes())
    bot.loop.create_task(connect_websocket())

    # 辞書更新
    await updatedict()

    # プレミアムチェック
    if not premium_user_check_loop.is_running():
        premium_user_check_loop.start()

    # 自動再接続
    await auto_join()

    # 保存タスク再開
    if not save_join_list_task.is_running():
        save_join_list_task.start()

    # 注意: watch_cog_changes() と watch_main_changes() は既に実行中なので再開しない

    logger.info("再初期化が完了しました")


async def save_join_list():
    savelist = []
    for server_id, text_ch_id in vclist.copy().items():
        guild = bot.get_guild(server_id)
        # 抜けたサーバーが vclist に残っていることがある
        if guild is None or guild.voice_client is None:
            continue
        savelist.append({"guild": server_id, "text_ch_id": text_ch_id, "voice_ch_id": guild.voice_client.channel.id,
                         "is_premium": server_id in premium_guild_dict,
                         "premium_value": premium_guild_dict.get(server_id, 0)})
    with open(os.path.dirname(os.path.abspath(__file__)) + "/" + f'bot_stop{_CLUSTER_SUFFIX}.json', 'wt', encoding='utf-8') as f:
        json.dump(savelist, f, ensure_ascii=False)


async def auto_join():
    embed = discord.Embed(
        title="Notice",
        description="復帰しました",
        color=discord.Colour.green(),
    )
    bot_stop_path = os.path.dirname(os.path.abspath(__file__)) + "/" + f"bot_stop{_CLUSTER_SUFFIX}.json"
    if not os.path.exists(bot_stop_path):
        return
    with open(bot_stop_path, encoding='utf-8') as f:
        json_list = json.load(f)
        print(json_list)
        voice_channlel_list = []
        for server_json in json_list:
            try:
                guild = bot.get_guild(server_json["guild"])
                if guild is None:
                    logger.error(f"Could not find guild with ID {server_json['guild']}")
                    continue

                text_channel = guild.get_channel(server_json["text_ch_id"])
                if text_channel is None:
                    logger.error(f"Could not find text channel with ID {server_json['text_ch_id']} in guild {guild.id}")
                    continue

                if text_channel.permissions_for(guild.me).send_messages:
                    await text_channel.send(embed=embed)

                voice_channel: VoiceChannel = guild.get_channel(server_json["voice_ch_id"])
                if voice_channel is None:
                    logger.error(f"Could not find voice channel with ID {server_json['voice_ch_id']} in guild {guild.id}")
                    continue

                if not (voice_channel.permissions_for(guild.me).connect and voice_channel.permissions_for(guild.me).speak):
                    logger.warning(f"Missing connect/speak perms in {voice_channel.id} in guild {guild.id}")
                    continue

                if len(voice_channel.voice_states) <= 0:
                    logger.error(f"Auto Join No Player voice channel {voice_channel.id} in guild {guild.id}")
                    continue

                # Check if already connected to a voice channel
                if guild.voice_client is not None:
                    logger.error(f"Already connected to a voice channel in guild {guild.id}, using existing connection")
                    await voice_channel.connect(cls=LavalinkVoiceClient)
                    vclist[guild.id] = server_json["text_ch_id"]
                else:
                    await voice_channel.connect(cls=LavalinkVoiceClient)
                    vclist[guild.id] = server_json["text_ch_id"]

                voice_channlel_list.append(voice_channel)
            except Exception as e:
                logging.warning(f"Error: {e}")
                pass

            if server_json["is_premium"] is True and "premium_value" in server_json:
                premium_server_list.append(guild.id)
                premium_guild_dict[server_json["guild"]] = server_json["premium_value"]

        await asyncio.sleep(10)

        for voice_channel in voice_channlel_list:
            if len(voice_channel.voice_states) <= 1:
                if voice_channel.guild.voice_client is not None:
                    await voice_channel.guild.voice_client.disconnect()
                vclist.pop(voice_channel.guild.id, None)
                logger.error(f"Auto Join No Player Disconnected from {voice_channel.guild.id}")
        print("自動再接続完了")
        print(vclist)


@bot.slash_command(description="辞書に単語を追加するのだ(全サーバー)", guild_ids=ManagerGuilds)
async def addglobaldict(ctx, surface: discord.Option(input_type=str, description="辞書に登録する単語"),
                  pronunciation: discord.Option(input_type=str, description="カタカナでの読み方", required=False),
                audio_file: discord.Option(discord.Attachment, description="ボイス辞書用音声ファイル(wav, mp3)", required=False)):
    print(surface)
    if surface == "":
        embed = discord.Embed(
            title="**Error**",
            description=f"空文字は登録できません。",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    if pronunciation is None and audio_file is None:
        embed = discord.Embed(
            title="**Error**",
            description=f"pronunciationまたはaudio_fileを指定してください",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    # 音声ファイル辞書登録
    if audio_file is not None and False:
        if await is_premium_check(ctx.author.id, 100) is False:
            embed = discord.Embed(
                title="**Error**",
                description=f"ボイス辞書は[プレミアムプラン](https://lenlino.com/?page_id=2510)限定機能です。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return
        if audio_file.size > MAX_UPLOAD_SIZE:
            embed = discord.Embed(
                title="**Error**",
                description=f"ファイルサイズは最大10MBまでです。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return
        # 実体がWAVか検証(content_type/filenameはクライアントが詐称可能なため信用しない)
        wav_bytes = await audio_file.read()
        if not is_valid_wav(wav_bytes):
            embed = discord.Embed(
                title="**Error**",
                description=f"wavファイルのみ利用できます。mp3などの場合はファイル変換サイトなどでwavに変換が必要です。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return

        file_name = f"{uuid.uuid4()}.wav"
        voice_path = (f"{user_dict_loc}/audio_data"
                      f"/9686")
        pronunciation = f"#%&${file_name}#%&$"
        os.makedirs(voice_path, exist_ok=True)
        if len(surface) > 50:
            embed = discord.Embed(
                title="**Error**",
                description=f"50文字以下の単語のみ登録できます。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return

        embed = discord.Embed(
            title="**Add Dict**",
            description=f"グローバル辞書に音声登録を申請しました。",
            color=discord.Colour.brand_green(),
        )
        embed.add_field(name="surface", value=surface)
        embed.add_field(name="pronunciation", value=audio_file.url)
        await ctx.respond(embed=embed, attachments=audio_file)
        return

    # await update_private_dict(9686, surface, pronunciation)
    embed = discord.Embed(
        title="**Add Dict**",
        description="グローバル辞書に単語登録を申請しました。",
        color=discord.Colour.brand_green(),
    )
    embed.add_field(name="surface", value=surface)
    embed.add_field(name="pronunciation", value=pronunciation)
    res = await ctx.respond(embed=embed)
    message = await res.original_response()
    await message.add_reaction("⭕")
    await message.add_reaction("❌")

    # await updatedict()


@bot.slash_command(description="辞書から単語を削除するのだ(全サーバー)", guild_ids=ManagerGuilds)
async def deleteglobaldict(ctx, uuid: discord.Option(input_type=str, description="辞書から削除する単語", required=True)):
    headers = {'Content-Type': 'application/json', }
    embed = discord.Embed(
        title="**Delete Dict**",
        description=f"グローバル辞書に単語削除を申請しました。",
        color=discord.Colour.brand_red(),
    )
    # await delete_private_dict(9686, uuid)
    """for d_host in premium_host_list:
        response2 = requests.delete(
            f'http://{d_host}/user_dict_word/{uuid}',
            headers=headers,
            timeout=(3.0, 10)
        )
        embed.add_field(name="uuid", value=response2.text)"""
    embed.add_field(name="削除する単語", value=uuid)

    res = await ctx.respond(embed=embed)
    message = await res.original_response()
    await message.add_reaction("⭕")
    await message.add_reaction("❌")

'''@bot.slash_command(description="目覚ましや時報などを設定できます")
async def alart(ctx, time: discord.Option(input_type=str, description="時刻 例 19:00", required=True),
                loop: discord.Option(input_type=discord.Option.input_type.boolean, description="ループ設定", required=False, default=True)):
    pass'''


async def _pool_init(conn):
    await conn.execute("SET statement_timeout = '10s'")


async def get_connection(retries=6):
    dsn = 'postgresql://{user}:{password}@{host}:{port}/{dbname}'.format(
        user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT, dbname=DB_NAME
    )
    for attempt in range(retries):
        try:
            return await asyncpg.create_pool(
                dsn, min_size=0, max_size=20, command_timeout=10, setup=_pool_init
            )
        except (asyncpg.TooManyConnectionsError, ConnectionError, OSError, asyncio.TimeoutError) as e:
            wait = min(2 ** attempt, 30) + random.uniform(0, 1.5)
            logger.warning(f"pool作成失敗 ({attempt + 1}/{retries}): {e} — {wait:.1f}秒後に再試行")
            await asyncio.sleep(wait)
    raise RuntimeError("DBプール作成に失敗しました")


_JSONB_COLUMNS = {"auto_join", "member_voices"}


def _decode_db_value(id, val, default):
    if val is None:
        return default
    if id in _JSONB_COLUMNS and isinstance(val, str):
        try:
            return json.loads(val)
        except Exception:
            return default
    return val


async def getdatabase(userid, id, default=None, table="voice"):
    sid = str(userid)
    if bot.pool is None:
        logger.error("pool is None/get database")
        bot.pool = await get_connection()
    try:
        async with bot.pool.acquire() as conn:
            val = await conn.fetchval(
                f'SELECT {id} FROM {table} WHERE "id" = $1;', sid
            )
            if val is None:
                exists = await conn.fetchval(
                    f'SELECT 1 FROM {table} WHERE "id" = $1;', sid
                )
                if exists is None:
                    if table == "voice":
                        await conn.execute(
                            f'INSERT INTO {table} (id, voiceid) VALUES ($1, 3);', sid
                        )
                    elif table == "guild":
                        await conn.execute(
                            f'INSERT INTO {table} (id) VALUES ($1);', sid
                        )
    except (asyncpg.exceptions.QueryCanceledError, asyncio.TimeoutError) as e:
        logger.warning(f"DB timeout {table}.{id}/{sid}: {e}")
        return default
    return _decode_db_value(id, val, default)


async def fetch_row(userid, table):
    sid = str(userid)
    if bot.pool is None:
        bot.pool = await get_connection()
    try:
        async with bot.pool.acquire() as conn:
            row = await conn.fetchrow(f'SELECT * FROM {table} WHERE "id" = $1;', sid)
            if row is None:
                if table == "voice":
                    await conn.execute('INSERT INTO voice (id, voiceid) VALUES ($1, 3);', sid)
                elif table == "guild":
                    await conn.execute('INSERT INTO guild (id) VALUES ($1);', sid)
                row = await conn.fetchrow(f'SELECT * FROM {table} WHERE "id" = $1;', sid)
            return row
    except (asyncpg.exceptions.QueryCanceledError, asyncio.TimeoutError) as e:
        logger.warning(f"DB timeout fetch_row {table}/{sid}: {e}")
        return None


def row_get(row, key, default=None):
    if row is None:
        return default
    try:
        val = row[key]
    except (KeyError, IndexError):
        return default
    return _decode_db_value(key, val, default)


async def setdatabase(userid, id, value, table="voice"):
    if id in _JSONB_COLUMNS and not isinstance(value, (str, bytes)) and value is not None:
        value = json.dumps(value)
    async with bot.pool.acquire() as conn:
        rows = await conn.fetchrow(f'SELECT {id} from {table} where "id" = $1;', (str(userid)))
        if rows is None:
            await conn.execute(f'INSERT INTO {table} (id) VALUES ($1);', (str(userid)))
            rows = await conn.fetchrow(f'SELECT {id} from {table} where id = $1;', (str(userid)))
        await conn.execute(f'UPDATE {table} SET {id} = $1 WHERE "id" = $2;', value, str(userid))
        return rows[0]


async def text2wav(text, voiceid, is_premium: bool, speed="100", pitch="0", guild_id="0", is_self_upload=False):

    if voiceid >= 7000:
        target_host = f"{coeiroink_host}"
        voiceid -= 1000
    elif voiceid >= 6000:
        target_host = f"{lighttone_host}"
        voiceid -= 6000
    elif voiceid >= 5000:
        target_host = f"{aivis_host}"
        voiceid -= 5000
    elif voiceid >= 4000:
        target_host = f"{aques_host}"
        voiceid -= 4000
    elif voiceid >= 3000:
        target_host = f"{aivoice_host}"
        voiceid -= 3000
    elif voiceid >= 2000:
        target_host = f"{sharevox_host}"
        voiceid -= 2000
    elif voiceid >= 1000:
        target_host = f"{coeiroink_host}"
        voiceid -= 1000
    else:
        target_port = 50021

        target_host = premium_host_list[bot.voiceapi_counter]
        if bot.voiceapi_counter + 1 >= len(premium_host_list):
            bot.voiceapi_counter = 0
        else:
            bot.voiceapi_counter += 1

    filename = None
    return await generate_wav(text, voiceid, filename, target_host=target_host,
                              is_premium=is_premium, speed=speed, pitch=pitch, guild_id=guild_id, is_self_upload=is_self_upload)

free_voice_list: list = [3,1,42,8,5,14,2,76,10,7,75,22,0,58,60,45,47,4,46,61,54,66,38]

async def generate_wav(text, speaker=1, filepath=None, target_host='localhost', target_port=50021,
                       is_premium=False, speed="100", pitch="0", guild_id="0", is_self_upload=False):
    params = (
        ('text', text),
        ('speaker', speaker),
    )


    if int(speed) < 80:
        speed = 100

    use_gpu_server = False
    if is_use_gpu_server and speaker in free_voice_list:
        use_gpu_server = True
    elif is_use_gpu_server and is_premium:
        if vclist_len >= 1500:
            use_gpu_server = True
        elif vclist_len >= 800 and await is_premium_check(guild_id, 300):
            use_gpu_server = True
        elif await is_premium_check(guild_id, 500):
            use_gpu_server = True



    len_limit = 80
    if is_premium:
        conn = bot.premium_conn
        len_limit = 160
    elif is_use_gpu_server:
        conn = bot.default_gpu_conn
    else:
        conn = bot.default_conn

    # Generate audio data directly
    try:

        # COEIROINKAPI用に対応
        if coeiroink_host == target_host or sharevox_host == target_host:
            # return await synthesis_coeiroink(target_host, conn, text, speed, pitch, speaker, filepath)
            return await synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath, volume=0.8,
                                   query_host=target_host, is_self_upload=is_self_upload)
        elif aivoice_host == target_host:
            return await synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath, is_self_upload=is_self_upload)
        elif aivis_host == target_host:
            return await synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath, query_host=target_host, is_self_upload=is_self_upload)
        elif lighttone_host == target_host:
            return await synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath, query_host=target_host, is_self_upload=is_self_upload)
        elif aques_host == target_host:
            return await synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath, query_host=query_host, is_self_upload=is_self_upload)
        else:
            if use_gpu_server is not True and vclist_len >= 1500:
                use_gpu_server = True
                speaker = 3
            return await synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath,
                                use_gpu_server=use_gpu_server, query_host=voicevox_query_host, is_self_upload=is_self_upload)
    except Exception as e:
        logger.error(f"音声生成中にエラーが発生しました: {e}")
        return "failed"


async def synthesis_coeiroink(target_host, conn, text, speed, pitch, speaker, filepath):
    try:
        text_json = {"text": text}
        async with aiohttp.ClientSession(connector_owner=False, connector=conn) as private_session:
            async with private_session.post(f'http://{target_host}/v1/estimate_prosody',
                                            json=text_json,
                                            timeout=30) as response1:
                if response1.status != 200:
                    return False
                headers = {'Content-Type': 'application/json', }
                query_json = {}
                query_json["speedScale"] = int(speed) / 100
                query_json["pitchScale"] = int(pitch) / 100
                query_json["styleId"] = speaker
                query_json["text"] = text
                query_json["prosodyDetail"] = (await response1.json())["detail"]
                query_json["volumeScale"] = 0.8
                query_json["intonationScale"] = 1
                query_json["prePhonemeLength"] = 0.1
                query_json["postPhonemeLength"] = 0.1
                query_json["outputSamplingRate"] = 24000

            async with private_session.post(f'http://{target_host}/v1/style_id_to_speaker_meta?styleId={speaker}',
                                            headers=headers,
                                            timeout=30) as response_speaker_res:
                query_json["speakerUuid"] = (await response_speaker_res.json())["speakerUuid"]

            async with private_session.post(f'http://{target_host}/v1/synthesis',
                                            headers=headers,
                                            json=query_json,
                                            timeout=30) as response2:
                if response2.status != 200:
                    return False

                try:
                    async with aiofiles.open(os.path.dirname(os.path.abspath(__file__)) + "/" + filepath,
                                             mode='wb') as f:
                        await f.write(await response2.read())
                    return True
                except ReadTimeout:
                    return False
    except:
        return False


def get_temp_name():
    global counter
    counter += 1
    if counter > 500:
        counter = 0
    return "temp" + str(counter) + ".wav"


async def synthesis(target_host, conn, params, speed, pitch, len_limit, speaker, filepath=None, volume=1.0,
                    use_gpu_server=False, query_host=None, is_self_upload=False):
    try:
        global is_use_gpu_server
        global is_use_gpu_server
        if query_host is None:
            query_host = target_host
        if filepath is not None:
            dir = os.path.dirname(os.path.abspath(__file__)) + "/" + filepath
        text = dict(params).get('text', '')
        if filepath is None and use_gpu_server and is_use_gpu_server and is_lavalink and not is_self_upload:
            return f"usegpu_{gpu_host}_{query_host}_{speaker}_{text}"
        elif filepath is None and is_lavalink and not is_self_upload:
            return f"usegpu_{target_host}_{query_host}_{speaker}_{text}"
        async with aiohttp.ClientSession(connector_owner=False, connector=conn, timeout=ClientTimeout(connect=5)) as private_session:
            async with private_session.post(f'http://{query_host}/audio_query',
                                            params=params,
                                            timeout=ClientTimeout(total=5)) as response1:
                if response1.status != 200:
                    logger.warning(await response1.json())
                    return "failed"

                # 同一IPで出力
                if response1.headers.get("x-address"):
                    target_host = response1.headers.get("x-address")

                #AIVOICEは１回で終了
                if target_host == aivoice_host:

                    try:
                        if use_lavalink_upload:
                            return await response1.read()
                        if filepath is None:
                            dir = os.path.dirname(os.path.abspath(__file__)) + "/output/" + get_temp_name()
                        async with aiofiles.open(dir,
                                                 mode='wb') as f:
                            await f.write(await response1.read())
                        return dir
                    except ReadTimeout:
                        return "failed"

                headers = {'Content-Type': 'application/json', }
                query_json = await response1.json()
                query_json["speedScale"] = int(speed) / 100
                query_json["pitchScale"] = int(pitch) / 100
                query_json["outputStereo"] = False
                query_json["volumeScale"] = volume

                '''print(query_json)

                for phrase in query_json["accent_phrases"]:
                    for mora in phrase["moras"]:
                        mora["vowel_length"] /= 2
                        if mora["consonant_length"] is not None:
                            mora["consonant_length"] /= 2

                print(query_json)'''

            if len(query_json["kana"]) > len_limit:
                #print(query_json["kana"])
                ikaryaku = query_json["kana"][:len_limit]
                if ikaryaku[-1] == "'":
                    ikaryaku += "イカリャク"
                elif ikaryaku[-1] == "/" or ikaryaku[-1] == "、":
                    ikaryaku += "イカリャク'"
                elif ikaryaku.rfind("'") > ikaryaku.rfind('/') > ikaryaku.rfind('、'):
                    ikaryaku += "/イカリャク'"
                elif ikaryaku.rfind("'") > ikaryaku.rfind('、') > ikaryaku.rfind('/'):
                    ikaryaku += "/イカリャク'"
                else:
                    ikaryaku += "'/イカリャク'"
                #print(ikaryaku)
                params_len = (
                    ('text', ikaryaku),
                    ('speaker', speaker),
                    ('is_kana', "true")
                )
                async with private_session.post(f'http://{query_host}/accent_phrases',
                                                params=params_len) as response3:
                    query_json["accent_phrases"] = await response3.json()

            if use_gpu_server and is_use_gpu_server:
                target_host = gpu_host
            async with private_session.post(f'http://{target_host}/synthesis',
                                            headers=headers,
                                            params=params,
                                            data=json.dumps(query_json)) as response2:
                if response2.status != 200:
                    '''if use_gpu_server:
                        is_use_gpu_server = False'''
                    logger.warning(await response2.json())
                    return "failed"
                response2_data = await response2.read()

            try:
                if lavalink_uploader is None:
                    if use_lavalink_upload:
                        return response2_data
                    if filepath is None:
                        dir = os.path.dirname(os.path.abspath(__file__)) + "/output/" + get_temp_name()
                    async with aiofiles.open(dir,
                                             mode='wb') as f:
                        await f.write(response2_data)
                else:
                    #ugokanaiyo
                    formdata = FormData()
                    formdata.add_field('file', await response2.read())
                    async with private_session.post(f'http://{lavalink_uploader}/send_wav',
                                                    data=formdata) as response3:
                        res_text = await response3.text()
                        if res_text != "error":
                            return res_text
                        else:
                            return "failed"
                return dir
            except ReadTimeout:
                return "failed"
    except:
        '''if use_gpu_server:
            is_use_gpu_server = False'''
        print(f"failed ({target_host}: {params} {speaker} use_gpu: {use_gpu_server})")
        import traceback
        traceback.print_exc()
        return "failed"


@bot.event
async def on_ready():
    print("起動しました")

@bot.event
async def on_guild_remove(guild):
    _private_dict_cache.pop(guild.id, None)


@bot.event
async def on_message(message: discord.Message):
    voice = message.guild.voice_client
    if voice and (message.channel.id == vclist.get(message.guild.id) or message.channel.id == voice.channel.id):
        output = message.content
        if output.startswith(("!", "！")):
            return
        if len(message.attachments) >= 1:
            output = "テンプファイル" + output
        if len(message.stickers) >= 1:
            output = output + " ".join(sticker.name for sticker in message.stickers)
        if message.snapshots and await getdatabase(message.guild.id, "is_readforward", True, "guild"):
            for snap in message.snapshots:
                fwd = snap.message
                if fwd is None:
                    continue
                part = fwd.content
                if len(fwd.attachments) >= 1:
                    part = "テンプファイル" + part
                if len(fwd.stickers) >= 1:
                    part = part + " ".join(sticker.name for sticker in fwd.stickers)
                output = f"{output} テンソウ {part}".strip() if output else f"転送 {part}"
        await add_yomiage_queue(message.author, message.guild, output)

@bot.event
async def on_application_command_error(ctx: discord.ApplicationContext, error: discord.DiscordException):
    # Log the error
    uid = uuid.uuid4()
    logger.error(f"Application command error: {error} uuid: {uid}")

    # Send a user-friendly error message
    try:
        await ctx.respond(f"コマンドの実行中にエラーが発生しました。しばらく経ってからもう一度お試しください。uuid: {uid}", ephemeral=True)
    except discord.errors.InteractionResponded:
        try:
            await ctx.send_followup(f"コマンドの実行中にエラーが発生しました。しばらく経ってからもう一度お試しください。uuid: {uid}", ephemeral=True)
        except Exception as e:
            logger.error(f"Failed to send error message: {e} uuid: {uid}")

@dataclass
class YomiageQueue:
    member: discord.member
    guild: discord.guild
    text: str
    no_read_name: bool = False


yomiage_queue = {}
last_reader_by_guild = {}
last_texts_by_guild = {}
cleanup_tasks = {}


async def _delayed_queue_cleanup(guild_id, delay=10):
    try:
        await asyncio.sleep(delay)
        if guild_id not in yomiage_queue:
            last_reader_by_guild.pop(guild_id, None)
            last_texts_by_guild.pop(guild_id, None)
    finally:
        cleanup_tasks.pop(guild_id, None)

async def add_yomiage_queue(member, guild, text: str, no_read_name=False):
    recent = last_texts_by_guild.get(guild.id, [])
    if len(recent) >= 2 and recent[0] == text and recent[1] == text:
        return
    last_texts_by_guild[guild.id] = (recent + [text])[-2:]
    yomiage_queue.setdefault(guild.id, []).append(YomiageQueue(member, guild, text, no_read_name))
    if len(yomiage_queue.get(guild.id, [])) == 1:
        queue = yomiage_queue.get(guild.id, [])[0]
        await yomiage(queue.member, queue.guild, queue.text, queue.no_read_name)


def url_site_name(url):
    labels = (urllib.parse.urlsplit(url).hostname or "").split(".")
    if len(labels) < 2:
        return labels[0]
    if len(labels) >= 3 and labels[-2] in ("co", "ne", "or", "ac", "go", "com", "net", "org"):
        return labels[-3]
    return labels[-2]


async def yomiage(member, guild, text: str, no_read_name=False):
    is_premium = False
    time_sta = time.time()
    source = None
    output = text
    voice_id = None
    _t_marks = {}
    _t_prev = time.perf_counter()
    def _mark(name):
        nonlocal _t_prev
        now = time.perf_counter()
        _t_marks[name] = _t_marks.get(name, 0.0) + (now - _t_prev)
        _t_prev = now
    try:
        if text == "zundamon!!stop":
            del yomiage_queue[guild.id]
            print(f"クリアしました。guild: {guild.id}")
            return
        elif text.startswith("!") or text.startswith("！"):
            return
        g_row, v_row = await asyncio.gather(
            fetch_row(guild.id, "guild"),
            fetch_row(member.id, "voice"),
        )
        if member.id in (row_get(g_row, "mute_list", []) or []):
            return
        pattern = r"https?://[\w/:%#\$&\?\(\)~\.=\+\-@]+"
        pattern_emoji = r"\<:.+?\>"
        pattern_aniemoji = r"\<a.+?\>"
        pattern_mension = r"\<@.+?\>"
        pattern_spoiler = r"\|\|.*?\|\|"
        pattern_codeblock = "```.*?```"
        voice_id = None
        is_premium = guild.id in premium_server_list
        if stripe.api_key is None:
            is_premium = True
        output = text
        output = re.sub("\n", "", output)

        if output == "":
            return

        if row_get(g_row, "is_readname", False) and not no_read_name:
            skip_repeat = row_get(g_row, "is_skip_repeat_name", True)
            is_repeat = skip_repeat and last_reader_by_guild.get(guild.id) == member.id
            if not is_repeat:
                if row_get(g_row, "is_readsan", False):
                    output = member.display_name + "さん " + output
                else:
                    output = member.display_name + " " + output
        if not no_read_name:
            last_reader_by_guild[guild.id] = member.id

        true_max_limit = text_limit
        if is_premium:
            true_max_limit = text_limit_100

        user_limit_str = row_get(g_row, "text_limit", str(true_max_limit))
        try:
            user_limit = int(user_limit_str)
        except (ValueError, TypeError):
            user_limit = true_max_limit

        actual_limit = min(user_limit, true_max_limit)

        if len(output) > actual_limit:
            output = output[:actual_limit + 50]

        lang = row_get(g_row, "lang", "ja")
        is_translate = row_get(g_row, "is_translate", False)

        pattern_voice = r"\.v[0-9]*"
        pattern_pitch = r"\.p-?[0-9]+"
        pattern_speed = r"\.s[0-9]+"
        pitch_override = None
        speed_override = None
        if guild.id in premium_server_list:

            if re.search(pattern_voice, text) is not None:
                cmd = re.search(pattern_voice, text).group()
                if re.search("[0-9]", cmd) is not None:
                    voice_id = re.sub(r"\D", "", cmd)
            m_pitch = re.search(pattern_pitch, text)
            if m_pitch is not None:
                try:
                    pitch_override = max(-100, min(100, int(m_pitch.group()[2:])))
                except ValueError:
                    pitch_override = None
            m_speed = re.search(pattern_speed, text)
            if m_speed is not None:
                try:
                    speed_override = max(50, int(m_speed.group()[2:]))
                except ValueError:
                    speed_override = None
            '''if re.search(pattern, text) is not None and await getdatabase(guild.id, "is_readurl", True,
                                                                          "guild"):
                url = re.search(pattern, text).group()
                async with aiohttp.ClientSession() as session:
                    async with session.get(url=url, timeout=5) as response:
                        html = await response.text()
                        title = re.findall('<title>(.*)</title>', html)[0]
                        if title is not None:
                            if len(re.findall('<img(.*)>', html)) != 1:
                                output = re.sub(pattern, "ユーアールエル " + title, output)
                            else:
                                output = re.sub(pattern, "ユーアールエル画像省略", output)'''

        member_voices = row_get(g_row, "member_voices", {}) or {}
        guild_entry = member_voices.get(str(member.id)) if isinstance(member_voices, dict) else None
        if isinstance(guild_entry, str):
            guild_entry = {"voice": guild_entry}
        elif not isinstance(guild_entry, dict):
            guild_entry = {}
        if voice_id is None:
            if guild_entry.get("voice") is not None:
                voice_id = guild_entry["voice"]
            else:
                voice_id = row_get(v_row, "voiceid", 0)
        # サーバー設定でミュートされているボイスIDの場合は、ずんだもん(id:3)に切り替え
        try:
            current_voice_int = int(voice_id)
        except Exception:
            try:
                current_voice_int = int(str(voice_id))
            except Exception:
                current_voice_int = 3
        mute_voices = row_get(g_row, "mute_voice", [])
        if mute_voices and current_voice_int in mute_voices:
            voice_id = 3
        # 声の設定は全サーバー共通なので、AquesTalkは読み上げ時にも確認する
        elif 5000 > current_voice_int >= 4000 and not is_premium \
                and not await can_use_voice(current_voice_int, member.id, guild.id):
            voice_id = 3

        if lang == "ko":
            output = re.sub(pattern, lambda m: url_site_name(m.group()) + " 유알엘", output)
        elif lang == "ja":
            output = re.sub(pattern, lambda m: url_site_name(m.group()) + "のユーアールエル", output)

        _mark("pre")
        output = await henkan_private_dict(guild.id, output, is_premium)
        output = await henkan_private_dict(9686, output)
        _mark("dict")

        if row_get(g_row, "is_reademoji", True):
            output = emoji.demojize(output, language="ja")

        output = re.sub(pattern_emoji, "", output)
        output = re.sub(pattern_aniemoji, "", output)
        output = re.sub(pattern_voice, "", output)
        output = re.sub(pattern_pitch, "", output)
        output = re.sub(pattern_speed, "", output)
        output = re.sub(pattern_spoiler, "", output)
        output = re.sub(pattern_codeblock, "コードブロック省略", output)

        if is_premium and row_get(g_row, "is_readmention", True):
            output = await replace_mentions_with_names(output, guild)
        else:
            output = re.sub(pattern_mension, "", output)
        _mark("mention")

        if len(output) <= 0:
            return

        split_output = output.split("#%&$")
        wav_files = set()

        if is_premium:
            for i in range(len(split_output)):
                split_text = split_output[i].replace("/", "")
                voice_path = (f"{user_dict_loc}/audio_data"
                              f"/{guild.id}/{split_text}")
                voice_global_path = (f"{user_dict_loc}/audio_data"
                              f"/9686/{split_text}")
                if split_text.endswith(".wav") and os.path.isfile(voice_path):
                    split_output[i] = split_text
                    wav_files.add(split_output[i])
                elif split_text.endswith(".wav") and os.path.isfile(voice_global_path):
                    split_output[i] = f"global_{split_text}"
                    wav_files.add(split_output[i])
                else:
                    split_output[i] = await honyaku_and_ikaryaku(lang, split_output[i], voice_id, member.id, guild.id,
                                                                 is_premium, actual_limit, is_translate)
        else:
            split_output = [await honyaku_and_ikaryaku(lang, output, voice_id, member.id, guild.id, is_premium,
                                                       actual_limit, is_translate)]
        _mark("honyaku")

        if guild.voice_client is None:
            return
        #print(output)
        filename = ""

        done = True
        retry_count = 0
        output_list = []
        if len(split_output) > 1:
            output_list = split_output
        elif len(split_output[0]) > 10000:
            for i in range(0, len(split_output[0]), 100):
                output_list.append(split_output[0][i:i + 100])
        else:
            output_list.append(split_output[0])

        speed = row_get(v_row, "speed", 100)
        pitch = row_get(v_row, "pitch", 0)
        if guild_entry.get("speed") is not None:
            speed = guild_entry["speed"]
        if guild_entry.get("pitch") is not None:
            pitch = guild_entry["pitch"]
        if speed_override is not None:
            speed = speed_override
        if pitch_override is not None:
            pitch = pitch_override

        if row_get(g_row, "is_queue_speedup", True):
            queue_len = len(yomiage_queue.get(guild.id, []))
            if queue_len >= 5:
                try:
                    base_speed = int(speed)
                except (ValueError, TypeError):
                    base_speed = 100
                speed = min(300, max(base_speed, base_speed + (queue_len - 4) * 20))

        wav_list = []
        is_self_gen = len(output_list) > 1
        for gen_text in output_list:
            if gen_text == "":
                continue
            if gen_text in wav_files:
                if gen_text.startswith("global_"):
                    actual_name = os.path.basename(gen_text[len("global_"):].replace("\\", "/"))
                    filename = (f"{user_dict_loc}/audio_data"
                                f"/9686/{actual_name}")
                else:
                    safe_name = os.path.basename(gen_text.replace("\\", "/"))
                    filename = (f"{user_dict_loc}/audio_data"
                                f"/{guild.id}/{safe_name}")
                if use_lavalink_upload:
                    async with aiofiles.open(filename,
                                             mode='rb') as f:
                        filename = await f.read()
                        wav_list.append(filename)
                else:
                    wav_list.append(filename)
                continue

            # プレミアムではない＋サブボット
            if not is_premium and check_count_id is not None:
                logger.error(f"{guild.id} {voice_id} {await is_premium_check(guild.id, 100)} "
                             f"{await is_premium_check(member.id, 100)}")

            filename = await text2wav(gen_text, int(voice_id), is_premium,
                                      speed="100",
                                      pitch="0", guild_id=guild.id, is_self_upload=is_self_gen)
            _mark("tts")
            if filename != "failed":
                wav_list.append(filename)
                continue
            else:
                logger.error("合成失敗")
                return
        if len(wav_list) > 1:
            filename = await connect_waves(wave_list=wav_list)
            _mark("concat")
            if filename is None:
                logger.error("結合失敗")
                return

        if is_lavalink:
            try:
                player: lavalink.Player = guild.voice_client
                source_serch = await asyncio.wait_for(
                    LavalinkWavelink.Playable.search(filename, source=None, node=player.node),
                    timeout=5.0  # タイムアウトを5秒に設定
                )
            except asyncio.TimeoutError:
                logger.error("検索がタイムアウトしました！")
                return
            except Exception as e:
                logger.error(f"エラーが発生しました: {e}")
                return
            if len(source_serch) == 0:
                logger.error("結果が見つかりませんでした。")
                return
            source = source_serch[0]
            _mark("lavalink")
        else:
            source = await discord.FFmpegOpusAudio.from_probe(source=filename)
            _mark("ffmpeg")


    except Exception as e:
        logger.error(e)
        logger.error(f"{output} {voice_id}")
    else:
        if source is None:
            print(f"source is None/ {output}")
            return
        # 時間測定
        time_end = time.time()
        tim = time_end - time_sta
        if is_premium:
            premium_text = "P"
            voice_generate_time_list_p.append(tim)
        else:
            premium_text = ""
            voice_generate_time_list.append(tim)
        if tim > 3:
            marks_str = " ".join(f"{k}:{v:.2f}" for k, v in _t_marks.items())
            print(f"{premium_text} v:{voice_id} s:{speed} p:{pitch} t:{str(tim)} marks:[{marks_str}] text:{output}")

        if is_lavalink:
            player = guild.voice_client

            timescale = Timescale()
            speed = float(float(speed) / 100)
            pitch = float(float(pitch) / 100) + 1
            timescale.update(speed=speed, pitch=pitch)
            loop = 0
            while player.playing is True:
                await asyncio.sleep(1)
                loop += 1
                if loop > 10:
                    print(f"player: {output} {guild.id}")
                    logger.info(loop)
                if loop > 30:
                    logger.info("再接続")
                    channel = player.channel
                    await player.disconnect()
                    await asyncio.sleep(3)
                    if is_lavalink:
                        try:
                            await channel.connect(cls=LavalinkVoiceClient)
                        except Exception as e:
                            logger.error(e)
                            return
                    else:
                        await channel.connect()
                    logger.info("再接続完了")
                    break
            player = guild.voice_client
            ll_player = bot.lavalink.player_manager.get(guild.id)
            if player is None or ll_player is None:
                return
            ll_player.filters["timescale"] = timescale
            await ll_player.play(source, filters=list(ll_player.filters.values()))
        else:
            guild.voice_client.play(source)
    finally:
        yomiage_queue.get(guild.id, []).pop(0)
        if len(yomiage_queue.get(guild.id, [])) > 0:
            queue = yomiage_queue.get(guild.id, [])[0]
            asyncio.create_task(yomiage(queue.member, queue.guild, queue.text, queue.no_read_name))
        else:
            del yomiage_queue[guild.id]
            old = cleanup_tasks.get(guild.id)
            if old and not old.done():
                old.cancel()
            cleanup_tasks[guild.id] = asyncio.create_task(_delayed_queue_cleanup(guild.id))


async def replace_mentions_with_names(text, guild):
    # ユーザー・ロールメンションIDリスト取得
    user_ids = re.findall(r"<@(\d+)>", text)
    role_ids = re.findall(r"<@&(\d+)>", text)
    id_to_name = {}

    # ユーザーメンション置換辞書作成
    for user_id in user_ids:
        if user_id not in id_to_name:
            try:
                member = await guild.fetch_member(int(user_id))
                id_to_name[user_id] = "メンション" + member.display_name
            except Exception:
                id_to_name[user_id] = "メンション"

    # ロールメンション置換辞書作成
    for role_id in role_ids:
        if role_id not in id_to_name:
            try:
                role = guild.get_role(int(role_id))
                id_to_name[role_id] = "メンション" + role.name
            except Exception:
                id_to_name[role_id] = "メンション"

    # ユーザーメンション置換
    def user_replacer(match):
        uid = match.group(1)
        return id_to_name.get(uid, match.group(0))

    # ロールメンション置換
    def role_replacer(match):
        rid = match.group(1)
        return id_to_name.get(rid, match.group(0))

    # それぞれ置換
    text = re.sub(r"<@(\d+)>", user_replacer, text)
    text = re.sub(r"<@&(\d+)>", role_replacer, text)
    return text


async def connect_waves(wave_list):
    if use_lavalink_upload:
        bytes_list = [base64.b64encode(w).decode('utf-8') for w in wave_list]
    else:
        async def _read_b64(path):
            async with aiofiles.open(path, mode='rb') as f:
                return base64.b64encode(await f.read()).decode('utf-8')
        bytes_list = await asyncio.gather(*(_read_b64(p) for p in wave_list))

    try:
        headers = {'Content-Type': 'application/json', }
        async with aiohttp.ClientSession(connector_owner=False, connector=bot.premium_conn) as private_session:
            async with private_session.post(f'http://{host}/connect_waves',
                                            data=json.dumps(bytes_list), headers=headers,
                                            timeout=10) as response1:
                if response1.status != 200:
                    print((await response1.json())["detail"])
                    return None
                res_data = await response1.read()

        if use_lavalink_upload:
            return res_data
        filename = get_temp_name()
        try:
            dir = os.path.dirname(os.path.abspath(__file__)) + "/output/" + filename
            async with aiofiles.open(dir,
                                     mode='wb') as f:
                await f.write(res_data)
            return dir
        except ReadTimeout:
            return None

    except Exception as ex:
        logger.error(ex)
        return None

def remove_symbols_except_last(text):
    # 非記号（アルファベット、数字、空白、ひらがな、カタカナ、漢字）を全て許可
    symbols = re.findall(r'[^\w\sぁ-んァ-ヶ一-龥]', text)

    if symbols:
        # 最後の記号を取得
        last_symbol = symbols[-1]
        # 最後の記号以外の記号をすべて削除
        text = re.sub(r'[^\w\sぁ-んァ-ヶ一-龥]', '', text)
        # 最後の記号を末尾に追加
        text = text + last_symbol

    return text

def is_zh(in_str):
    """
    SJISに変換して文字数が減れば簡体字があるので中国語
    """
    return (set(in_str) - set(in_str.encode('sjis','ignore').decode('sjis'))) != set([])

ROMAJI = re.compile(r"(?:(?:[kstcnhmyrwgzdbpfj]|ch|sh|ts|[kgnhbpmrstzjdc]y)?[aiueo]|n(?!y?[aiueo])|([kstpcgdbzjf])(?=\1))+")
# ローマ字とも読めるが英語として扱う単語
ENGLISH_WORDS = {"youtube", "amazon", "wifi", "meme", "emote"}


def is_english_word(word):
    lower = word.lower()
    return (len(word) == 1 or lower in ENGLISH_WORDS or bool(alkana.get_kana(lower))
            or word.isupper() and len(word) <= 3 or not ROMAJI.fullmatch(lower))


def is_lighttone_native(text):
    """英語だけ・韓国語だけの文か。日本語が混ざる文やローマ字は日本語として読む"""
    if re.search(r"[ぁ-ヿ一-龯々]|w{4,}|\bw+\b", text):
        return False
    words = re.findall(r"(?<![a-zA-Z]['’])\b[a-zA-Z]+", text)
    if re.search("[ㄱ-ㅎㅏ-ㅣ가-힣]", text):
        return not words
    return any(len(w) > 1 for w in words) and all(is_english_word(w) for w in words)


async def honyaku_and_ikaryaku(lang, output, voice_id, member_id, guild_id, is_premium, actual_limit, is_translate):
    if lang == "ko":

        if len(output) <= 0:
            return ""
        output = re.sub("w{4,100}", "ㅋ", output)
        if re.search("[^w]", output) is None:
            output = "ㅋ"

        if voice_id is None:
            voice_id = await getdatabase(member_id, "voiceid", 0)
        if len(output) > 50:
            if is_premium:
                if len(output) > 100:
                    output = output[:100] + "이하 약어"
            else:
                output = output[:50] + "이하 약어"
        if not (7000 > int(voice_id) >= 6000 and is_lighttone_native(output)):
            output = toKana(output)
            output = output.replace(" ", "")
    elif lang == "ja":
        if (is_translate and (re.match("[ぁ-んァ-ヶー一-龯]", output) is None or is_zh(output))
            and await is_premium_check(guild_id, 300)):
            #print(output)
            output = await asyncio.to_thread(ts.translate_text, output, to_language="ja")
            #print("翻訳")

        if 7000 > int(voice_id) >= 6000:
            if is_lighttone_native(output):
                return output[:actual_limit]
            output = re.sub("[ㄱ-ㅎㅏ-ㅣ가-힣]+", lambda m: toKana(m.group()), output)

        if re.search("[a-zA-Z]", output):
            output = re.sub("[a-zA-Z]+", lambda m: alkana.get_kana(m.group()) or m.group(), output)
            output = (await romajitable.to_kana(output)).katakana
        if len(output) <= 0:
            return ""
        output = re.sub("w{4,100}", "ワラ", output)
        if re.search("[^w]", output) is None:
            output = "ワラ"

        if len(output) > actual_limit:
            output = output[:actual_limit] + "以下略"

    if 4000 > int(voice_id) >= 3000:
        output = remove_symbols_except_last(output)

    return output



@bot.event
async def on_voice_state_update(member, before, after):
    voicestate = member.guild.voice_client
    if after.channel is not None and voicestate is None and member.bot is False and (len(after.channel.members) == 1
                                                                                     or after.channel.guild.id in vclist.keys()):
        if after.channel.user_limit != 0 and after.channel.user_limit <= len(after.channel.members):
            return
        elif (after.channel.permissions_for(member.guild.me)).connect is False:
            return
        elif member.guild.me.timed_out is True:
            return

        json_str = await get_guild_setting(after.channel.guild.id)
        if json_str is None:
            return
        autojoin = json_str
        # Support multiple autojoin voice channels. Backward compatible with single value.
        target_voice_ids = []
        vcid = autojoin.get("voice_channel_id")
        vcids = autojoin.get("voice_channel_ids")
        if isinstance(vcids, list):
            # ensure ints
            try:
                target_voice_ids = [int(x) for x in vcids]
            except Exception:
                target_voice_ids = []
        if isinstance(vcid, (int, str)):
            try:
                target_voice_ids.append(int(vcid))
            except Exception:
                pass
        if int(after.channel.id) in target_voice_ids:

            guild_premium_user_id = int(await getdatabase(after.channel.guild.id, "premium_user", 0, "guild"))
            #print(guild_premium_user_id)
            #print(type(guild_premium_user_id))
            if (USAGE_LIMIT_PRICE > 0 and (
                await is_premium_check(member.id, USAGE_LIMIT_PRICE) or await is_premium_check(guild_premium_user_id,
                                                                                               USAGE_LIMIT_PRICE)) is False):
                return
            embed = discord.Embed(
                title="Connect",
                color=discord.Colour.brand_green(),
                description="tips: " + random.choice(tips_list)
            )
            if after.channel.guild.id in premium_server_list:
                premium_server_list.remove(after.channel.guild.id)
            if str(member.id) in premium_user_list:
                embed.set_author(name=f"Premium {await add_premium_guild_dict(member.id, after.channel.guild.id)}")
                premium_server_list.append(after.channel.guild.id)
            elif str(
                int(guild_premium_user_id)) in premium_user_list:
                embed.set_author(
                    name=f"Premium {await add_premium_guild_dict(guild_premium_user_id, after.channel.guild.id)}")
                premium_server_list.append(after.channel.guild.id)

            try:
                # 時間開けないと２重接続？
                await asyncio.sleep(1)
                # Check again if the bot is already connected to a voice channel
                if after.channel is None or after.channel.guild is None:
                    logger.error("Channel or guild is None, skipping connection attempt")
                    return
                if after.channel.guild.voice_client is not None:
                    logger.error("Already connected to a voice channel, skipping connection attempt")
                    return
                channel = after.channel.guild.get_channel(after.channel.id)
                if channel is None:
                    logger.error(f"Could not find channel with ID {after.channel.id}")
                    return
                perms = channel.permissions_for(channel.guild.me)
                if not (perms.connect and perms.speak):
                    logger.warning(f"Missing connect/speak perms in {channel.id}")
                    return
                await channel.connect(cls=LavalinkVoiceClient)
                # Resolve text channel for this voice channel: prefer mapping list "text_channel_ids" with same index as voice_channel_ids; fallback to single text_channel_id; otherwise use invoking text channel if available
                text_channel_id = None
                try:
                    if isinstance(autojoin.get("voice_channel_ids"), list) and isinstance(autojoin.get("text_channel_ids"), list):
                        vc_list = [int(x) for x in autojoin.get("voice_channel_ids")]
                        tc_list = [int(x) for x in autojoin.get("text_channel_ids")]
                        if int(after.channel.id) in vc_list:
                            idx = vc_list.index(int(after.channel.id))
                            if idx < len(tc_list):
                                text_channel_id = tc_list[idx]
                except Exception:
                    text_channel_id = None
                if text_channel_id is None:
                    text_channel_id = autojoin.get("text_channel_id")
                vclist[after.channel.guild.id] = text_channel_id
                if (after.channel.permissions_for(after.channel.guild.me)).deafen_members:
                    await after.channel.guild.me.edit(deafen=True)
                if await getdatabase(after.channel.guild.id, "is_joinnotice", True, "guild"):
                    notify_channel_id = vclist.get(after.channel.guild.id)
                    text_channel = after.channel.guild.get_channel(notify_channel_id) if notify_channel_id else None
                    if text_channel is not None and text_channel.permissions_for(after.channel.guild.me).send_messages:
                        await text_channel.send(embed=embed)
                    else:
                        logger.error(f"Could not find text channel with ID {notify_channel_id}")
            except Exception as e:
                logger.error(e)
                logger.error("自動接続")
                return


        return

    if voicestate is None:
        return

    if bot.user.id == member.id:
        return

    if after.channel is not None and after.channel.id == voicestate.channel.id and str(
        member.id) in premium_user_list and after.channel.guild.id not in premium_server_list:
        premium_server_list.append(after.channel.guild.id)
        await add_premium_guild_dict(member.id, after.channel.guild.id)
        embed = discord.Embed(
            title="Premium Mode",
            color=discord.Colour.yellow(),
            description="プレミアムモードに切り替わりました。"
        )
        try:
            if after.channel is None or after.channel.guild is None:
                logger.error("Channel or guild is None, skipping premium notification")
                return

            channel_id = vclist.get(after.channel.guild.id)
            if channel_id is None:
                logger.error(f"No text channel ID found for guild {after.channel.guild.id}")
                return

            text_channel = after.channel.guild.get_channel(channel_id)
            if text_channel is not None:
                await text_channel.send(embed=embed)
            else:
                logger.error(f"Could not find text channel with ID {channel_id}")
        except Exception as e:
            logger.error(f"Error sending premium notification: {e}")
            pass

    if await getdatabase(member.guild.id, "is_readjoin", False, "guild"):
        if after.channel is not None and before.channel is not None and after.channel.id == before.channel.id:
            return
        pattern_emoji = r"\<.+?\>"
        name = member.display_name
        name = await henkan_private_dict(member.guild.id, name)
        name = await henkan_private_dict(9686, name)
        name = re.sub(pattern_emoji, "", name)
        name = emoji.replace_emoji(name, "")
        if await getdatabase(member.guild.id, "is_readsan", False, "guild"):
            name += "さん"
        if after.channel is not None and after.channel.id == voicestate.channel.id:
            tmpl = await getdatabase(member.guild.id, "join_text", "&nameが入室したのだ、", "guild")
            await add_yomiage_queue(member, member.guild, tmpl.replace("&name", name), no_read_name=True)
        elif before.channel is not None and before.channel.id == voicestate.channel.id:
            tmpl = await getdatabase(member.guild.id, "leave_text", "&nameが退出したのだ、", "guild")
            await add_yomiage_queue(member, member.guild, tmpl.replace("&name", name), no_read_name=True)

    if (bot.user.id == member.id and after.channel is None) or (is_bot_only(voicestate.channel)):
        await voicestate.disconnect()

        if voicestate.guild.id in vclist:
            del vclist[voicestate.guild.id]
        remove_premium_guild_dict(voicestate.guild.id)
        return


# ボットのみか確認
def is_bot_only(channel):
    for member in channel.members:
        if member.bot is False:
            return False
    if len(channel.members) < len(channel.voice_states):
        return False
    return True


@bot.event
async def on_guild_join(guild):
    await guild.get_member(bot.user.id).edit(nick=BOT_NICKNAME)

vclist_len = 0

@tasks.loop(minutes=1)
async def status_update_loop():
    _t0 = time.perf_counter()
    _t_inner = 0.0
    _gs_count = 0
    for key in list(vclist):
        try:
            guild = bot.get_guild(key)
            if guild is None:
                if key in vclist:
                    del vclist[key]
                continue
            if guild.voice_client is None or guild.voice_client.channel is None:
                if key in vclist:
                    del vclist[key]
                remove_premium_guild_dict(str(guild.id))
                continue

            if await is_premium_check(guild.id, 100) is False:
                continue
            _ts = time.perf_counter()
            setting_json = await get_guild_setting(guild.id)
            _t_inner += time.perf_counter() - _ts
            _gs_count += 1
            alarm_setting_json = setting_json.get("alarm", [])
            if not alarm_setting_json:
                continue
            now_datetime = datetime.datetime.now()
            now_youbi = now_datetime.weekday()
            for alarm in alarm_setting_json:
                time_str = alarm.get("time", "2023/4/1 11:11")
                try:
                    alarm_datetime = datetime.datetime.strptime(time_str, "%Y/%m/%d %H:%M")
                except ValueError:
                    alarm_datetime = datetime.datetime.strptime(time_str, "%H:%M")
                alarm_youbi_list = alarm.get("loop", "1111111")
                if now_datetime.hour != alarm_datetime.hour or now_datetime.minute != alarm_datetime.minute:
                    continue
                if alarm_youbi_list[now_youbi] == "0":
                    continue
                alarm_message = alarm.get('message', 'アラームなのだ')
                asyncio.create_task(add_yomiage_queue(guild.me, guild, f"{alarm_message}"))

                channel_id = vclist.get(key)
                if channel_id is None:
                    logger.error(f"No text channel ID found for guild {key}")
                    continue

                channel = guild.get_channel(channel_id)
                if channel is None:
                    logger.error(f"Could not find channel with ID {channel_id} in guild {key}")
                    continue

                asyncio.create_task(channel.send(embed=discord.Embed(
                        title=f"Alarm",
                        description=f"{alarm_message}",
                        color=discord.Color.gold()
                    )))
        except Exception as e:
            logger.error(e)
            pass

    if len(voice_generate_time_list) != 0 and len(voice_generate_time_list_p) != 0:
        avarage = sum(voice_generate_time_list) / len(voice_generate_time_list)
        avarage_p = sum(voice_generate_time_list_p) / len(voice_generate_time_list_p)
    else:
        avarage = 0
        avarage_p = 0
    global is_use_gpu_server
    is_use_gpu_server = is_use_gpu_server_enabled
    global vclist_len
    local_vclen = len(vclist)
    # 各クラスタが自分の数を記録し、全クラスタ合計を取得して表示
    await report_cluster_stats(len(bot.guilds), local_vclen)
    totals = await get_total_stats()
    if totals is not None:
        total_guilds, total_voice = totals
    else:
        total_guilds, total_voice = len(bot.guilds), local_vclen
    text = f"{str(total_voice)}/{str(total_guilds)}読み上げ中\n N:{round(avarage, 1)}s P:{round(avarage_p, 1)}s"
    if check_count_id is not None:
        beta_count = await get_server_count()
        if beta_count is None:
            vclist_len = local_vclen
        else:
            print(beta_count)
            vclist_len = beta_count
    else:
        vclist_len = total_voice
    logger.info(text)
    voice_generate_time_list_p.clear()
    voice_generate_time_list.clear()
    non_premium_user.clear()
    await bot.wait_until_ready()
    await bot.change_presence(activity=discord.CustomActivity(text))

    if is_use_gpu_server_enabled:
        now_time = datetime.datetime.now().time()
        global is_use_gpu_server_time
        # 日を跨ぐもののみ対応
        is_use_gpu_server_time = gpu_start_time < now_time or now_time < gpu_end_time

async def get_server_count():
    url = check_count_id
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=5) as response:
                if response.status == 200:
                    text = await response.text()  # レスポンスのテキストを取得
                    server_count = int(text.strip())  # 取得した値を整数に変換
                    return server_count
                else:
                    print(f"エラー: ステータスコード {response.status}")
                    return None
    except aiohttp.ClientError as e:
        print(f"リクエストエラー: {e}")
        return None
    except ValueError:
        print("取得した値を整数に変換できませんでした。")
        return None


async def report_cluster_stats(guild_count, voice_count):
    """このbot・このクラスタの導入数/接続数を共有DBに記録する。"""
    if bot.pool is None or bot.user is None:
        return
    bot_id = bot.user.id
    try:
        async with bot.pool.acquire() as conn:
            async with conn.transaction():
                await conn.execute(
                    'DELETE FROM cluster_stats WHERE bot_id = $1 AND cluster_id = $2;',
                    bot_id, CLUSTER_ID)
                await conn.execute(
                    '''INSERT INTO cluster_stats (bot_id, cluster_id, guild_count, voice_count, updated_at)
                       VALUES ($1, $2, $3, $4, NOW());''',
                    bot_id, CLUSTER_ID, guild_count, voice_count)
    except Exception as e:
        logger.warning(f"cluster_stats報告失敗: {e}")


async def get_total_stats():
    """このbotの全クラスタ合計の(導入数, 接続数)を返す。120秒以上更新の無いクラスタは除外。"""
    if bot.pool is None or bot.user is None:
        return None
    bot_id = bot.user.id
    try:
        async with bot.pool.acquire() as conn:
            row = await conn.fetchrow(
                '''SELECT COALESCE(SUM(guild_count), 0) AS guilds,
                          COALESCE(SUM(voice_count), 0) AS voices
                   FROM cluster_stats
                   WHERE bot_id = $1 AND updated_at > NOW() - INTERVAL '120 seconds';''',
                bot_id)
            return int(row["guilds"]), int(row["voices"])
    except Exception as e:
        logger.warning(f"cluster_stats集計失敗: {e}")
        return None


async def add_premium_lopp(user_id, amount):
    global premium_user_list
    global premium_server_list_300
    global premium_server_list_500
    global premium_server_list_1000

    premium_user_list.append(user_id)
    premium_guild_list = []
    for i in range(1, 4):
        p_guild = await getdatabase(str(user_id).replace(" ", ""), f"premium_guild{i}", "0")
        if p_guild.replace(" ", "") == "0":
            continue
        premium_guild_list.append(str(p_guild))

    if amount == 300:
        premium_server_list_300.append(user_id)
        premium_server_list_300.extend(premium_guild_list)
    elif amount == 500:
        premium_server_list_500.append(user_id)
        premium_server_list_500.extend(premium_guild_list)
    elif amount == 1000:
        premium_server_list_1000.append(user_id)
        premium_server_list_1000.extend(premium_guild_list)
    elif amount == 100:
        premium_user_list.extend(premium_guild_list)


@tasks.loop(hours=24)
async def dict_and_cache_loop():
    await bot.wait_until_ready()
    global GLOBAL_DICT_CHECK
    if GLOBAL_DICT_CHECK is True:
        print("実行")
        # 辞書登録チェック
        channel = bot.get_channel(DictChannel)
        if channel is None:
            logger.error(f"Could not find dictionary channel with ID {DictChannel}")
            return

        async for mes in channel.history(before=(datetime.datetime.now() + datetime.timedelta(days=-1))):
            if len(mes.embeds) == 0:
                continue
            embed = mes.embeds[0]
            embed_fields = embed.fields
            reactions = mes.reactions
            if embed.description == "グローバル辞書に単語登録を申請しました。":
                tango = embed_fields[0].value
                yomi = embed_fields[1].value
                if reactions[0].count >= reactions[1].count:
                    await update_private_dict(9686, tango, yomi)
                    embed.description = "グローバル辞書に単語が登録されました。"
                else:
                    embed.description = "適切な登録ではないため登録が拒否されました。"
                await mes.edit(embed=embed)
            elif embed.description == "グローバル辞書に音声登録を申請しました。":
                tango = embed_fields[0].value
                yomi = embed_fields[1].value
                if reactions[0].count >= reactions[1].count:
                    file_name = f"{uuid.uuid4()}.wav"
                    voice_path = (f"{user_dict_loc}/audio_data"
                                  f"/9686")
                    pronunciation = f"#%&${file_name}#%&$"
                    await update_private_dict(9686, tango, pronunciation)
                    try:
                        async with aiofiles.open(voice_path + "/" + file_name,
                                                 mode='wb') as f:
                            await f.write(await mes.attachments[0].read())
                    except ReadTimeout:
                        return
                    embed.description = "グローバル辞書に音声が登録されました。"
                else:
                    embed.description = "適切な登録ではないため登録が拒否されました。"
                await mes.edit(embed=embed)
            elif embed.description == "グローバル辞書に単語削除を申請しました。":
                tango = embed_fields[0].value
                if reactions[0].count >= reactions[1].count:
                    await delete_private_dict(9686, tango)
                    embed.description = "グローバル辞書から単語が削除されました。"
                else:
                    embed.description = "適切な削除ではないため削除が拒否されました。"
                await mes.edit(embed=embed)


@tasks.loop(minutes=10)
async def save_join_list_task():
    await save_join_list()


@tasks.loop(minutes=10)
async def premium_user_check_loop():
    if premium_user_check_loop.current_loop != 0:
        await asyncio.sleep(random.uniform(0, 600))
    if check_premium_id is None:
        return
    global premium_user_list
    global premium_server_list_300
    global premium_server_list_500
    global premium_server_list_1000
    count = 0

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(check_premium_id, timeout=5) as response:
                if response.status == 200:
                    response_json = await response.json()
                else:
                    print(f"エラー: ステータスコード {response.status}")
                    return
    except aiohttp.ClientError as e:
        print(f"リクエストエラー: {e}")
        return
    except ValueError:
        print("取得した値を整数に変換できませんでした。")
        return

    premium_user_list.clear()
    premium_server_list_300.clear()
    premium_server_list_500.clear()
    premium_server_list_1000.clear()
    for (amount, value) in response_json.items():
        for user_id in value:
            await add_premium_lopp(user_id, int(amount))
            count += 1

    print(f"プレミアム数: {count}")


@premium_user_check_loop.before_loop
async def before_premium_user_check_loop():
    await bot.wait_until_ready()


async def watch_cog_changes():
    """commandsディレクトリの変更を監視してコグを自動リロード"""
    commands_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commands")
    logger.info(f"コグの自動リロードを開始: {commands_dir}")

    async for changes in awatch(commands_dir):
        for change_type, file_path in changes:
            if file_path.endswith('.py') and not file_path.endswith('__pycache__'):
                # 変更されたファイル名からモジュール名を取得
                module_name = os.path.splitext(os.path.basename(file_path))[0]
                extension_name = f"commands.{module_name}"

                logger.info(f"ファイル変更検知: {file_path}")

                # コグがロードされている場合はリロード、されていない場合はロード
                try:
                    if extension_name in bot.extensions:
                        bot.reload_extension(extension_name)
                        logger.info(f"コグをリロードしました: {extension_name}")
                    else:
                        bot.load_extension(extension_name)
                        logger.info(f"コグをロードしました: {extension_name}")
                except Exception as e:
                    logger.error(f"コグのリロードに失敗: {extension_name}, エラー: {e}")

        # 短い遅延を追加して、複数の変更を一度に処理
        await asyncio.sleep(0.5)


async def watch_main_changes():
    """main.pyの変更を監視して再起動"""
    main_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py")
    logger.info(f"main.pyの変更監視を開始: {main_file}")

    async for changes in awatch(main_file):
        logger.info(f"main.py変更検知: {changes}")
        await stop()
        break

    # 10分の倍数になるまで待機
    while datetime.datetime.now().minute % 10 != 0:
        await asyncio.sleep(0.1)


async def watch_stop_signal():
    """他クラスタからの停止シグナルを監視して自分も停止する"""
    path = cluster_signal.signal_path(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.exists(path):
        # awatch は監視対象が無いと開始できないので空で作る。
        # issued_at を持たないため、これを検知した他クラスタが誤停止することはない。
        with open(path, "wt", encoding="utf-8") as f:
            json.dump({}, f)
    logger.info(f"停止シグナルの監視を開始: {path}")

    async def changes():
        yield  # 起動中に届いていたシグナルも確認する
        async for _ in awatch(path):
            yield

    async for _ in changes():
        try:
            with open(path, encoding="utf-8") as f:
                payload = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"停止シグナルの読み込みに失敗: {e}")
            continue
        if not cluster_signal.should_stop(payload, CLUSTER_ID, _PROCESS_STARTED_AT):
            continue
        logger.warning(f"停止シグナル受信 (発行元 cluster {payload.get('issued_by')})")
        await stop(payload.get("message"))
        break


@tasks.loop(minutes=1, count=1)
async def init_loop():
    # 遅いコールバック検出（イベントループブロックの犯人特定用）
    # loop = asyncio.get_event_loop()
    # loop.set_debug(True)
    # loop.slow_callback_duration = 0.5
    # logger.warning("slow_callback_duration=0.5s + debug mode 有効化")
    # bot属性を使用してグローバル状態を管理（コグリロード時も永続化）
    bot.default_conn = aiohttp.TCPConnector(limit=20, limit_per_host=5)
    bot.default_gpu_conn = aiohttp.TCPConnector(limit=20, limit_per_host=5)
    bot.premium_conn = aiohttp.TCPConnector(limit=20, limit_per_host=5)

    print("起動")

    bot.pool = await get_connection()

    await initdatabase()
    await init_voice_list()
    status_update_loop.start()
    auto_restart.start()

    dict_and_cache_loop.start()
    bot.add_view(ActivateButtonView())
    bot.loop.create_task(connect_nodes())
    bot.loop.create_task(connect_websocket())
    # ここで止まると、下の変更監視や停止シグナルの監視が始まらない
    try:
        await updatedict()
    except Exception as e:
        logger.error(f"辞書の同期に失敗: {e!r}")
    premium_user_check_loop.start()
    await bot.wait_until_ready()
    try:
        await auto_join()
    except Exception as e:
        logger.error(f"自動再接続に失敗: {e!r}")
    save_join_list_task.start()

    # コグの自動リロードとmain.pyの変更監視を開始
    bot.loop.create_task(watch_cog_changes())
    bot.loop.create_task(watch_main_changes())
    logger.info("watch_cog_changes, watch_main_changes を開始しました")

    # 複数クラスタ構成のときだけ、他クラスタからの停止シグナルを監視する
    if CLUSTER_COUNT > 1:
        bot.loop.create_task(watch_stop_signal())
        logger.info("watch_stop_signal を開始しました")


async def save_customemoji(custom_emoji, kana):
    with open("custom_emoji.json") as f:
        json_data = json.load(f)
    json_data.update({custom_emoji: {"ja": " " + kana + " "}})
    with open('custom_emoji.json', 'wt') as f:
        json.dump(json_data, f, ensure_ascii=False)
    importlib.reload(emoji)
    emoji.EMOJI_DATA.update(json_data)


async def updatedict():
    '''with open("custom_emoji.json", ) as f:
        json_data = json.load(f)
    emoji.EMOJI_DATA.update(json_data)'''

    headers = {'Content-Type': 'application/json', }
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f'http://{host}/user_dict',
            headers=headers,
            timeout=10
        ) as response2:
            result = await response2.json()
            print(result)
        for d_host in premium_host_list:
            async with session.post(f'http://{d_host}/import_user_dict?override=true',
                                    headers=headers,
                                    data=json.dumps(result),
                                    timeout=30) as response1:
                print(response1)


@bot.slash_command(name="dict", description="辞書の追加/削除/表示をするのだ(サーバー個別)")
async def dict_cmd_entry(ctx,
                         action: discord.Option(str, description="操作", choices=[
                             discord.OptionChoice(name="追加(add)", value="add"),
                             discord.OptionChoice(name="削除(remove)", value="remove"),
                             discord.OptionChoice(name="表示(show)", value="show"),
                         ]),
                         surface: discord.Option(input_type=str, description="対象の単語(add/remove時)", required=False),
                         pronunciation: discord.Option(input_type=str, description="カタカナでの読み方(add時)", required=False),
                         audio_file: discord.Option(discord.Attachment, description="ボイス辞書用音声ファイル(add時)", required=False),
                         dict_file: discord.Option(discord.Attachment, description="インポート用辞書ファイル(add時)", required=False)):
    if action == "remove":
        await deletedict_local(ctx, surface)
        return
    if action == "show":
        await showdict_local(ctx)
        return
    await adddict_local(ctx, surface, pronunciation, audio_file, dict_file)


async def adddict_local(ctx, surface, pronunciation, audio_file, dict_file):
    print(surface)
    if dict_file is not None:
        print(dict_file.content_type)
        if str(dict_file.content_type).split(";")[0] not in ["application/json"]:
            embed = discord.Embed(
                title="**Error**",
                description=f"JSONファイルを指定してください。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return
        import_dict: dict = json.loads((await dict_file.read()).decode('utf-8'))
        for content in import_dict.keys():
            if content.startswith('/') and content.endswith('/') and len(content) >= 3 and not is_valid_regex(content[1:-1]):
                continue
            if await update_private_dict(ctx.guild.id, content, import_dict.get(content)) is not True:
                embed = discord.Embed(
                    title="**Error**",
                    description=f"登録数の上限に達しました。\n"
                                f"{content}まで登録しました。",
                    color=discord.Colour.brand_red(),
                )
                await ctx.respond(embed=embed)
                return
        embed = discord.Embed(
            title="**Import Dict**",
            description=f"{len(import_dict)}件を辞書に登録しました。",
            color=discord.Colour.brand_green(),
        )
        await ctx.respond(embed=embed)
        return


    if surface is None or surface == "":
        embed = discord.Embed(
            title="**Error**",
            description=f"空文字は登録できません。",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    if pronunciation is None and audio_file is None:
        embed = discord.Embed(
            title="**Error**",
            description=f"pronunciationまたはaudio_fileを指定してください",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return

    if surface.startswith('/') and surface.endswith('/') and len(surface) >= 3 and not is_valid_regex(surface[1:-1]):
        embed = discord.Embed(
            title="**Error**",
            description=f"不正な正規表現です。",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return

    # 音声ファイル辞書登録
    if audio_file is not None:
        if (await is_premium_check(ctx.author.id, 100) or await is_premium_check(ctx.guild.id, 100)) is False:
            embed = discord.Embed(
                title="**Error**",
                description=f"ボイス辞書は[プレミアムプラン](https://lenlino.com/?page_id=2510)限定機能です。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return
        if audio_file.size > MAX_UPLOAD_SIZE:
            embed = discord.Embed(
                title="**Error**",
                description=f"ファイルサイズは最大10MBまでです。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return
        # 実体がWAVか検証(content_type/filenameはクライアントが詐称可能なため信用しない)
        wav_bytes = await audio_file.read()
        if not is_valid_wav(wav_bytes):
            embed = discord.Embed(
                title="**Error**",
                description=f"wavファイルのみ利用できます。mp3などの場合はファイル変換サイトなどでwavに変換が必要です。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return

        file_name = f"{uuid.uuid4()}.wav"
        voice_path =  (f"{user_dict_loc}/audio_data"
                       f"/{ctx.guild.id}")
        pronunciation = f"#%&${file_name}#%&$"
        os.makedirs(voice_path, exist_ok=True)
        if len(surface) > 50:
            embed = discord.Embed(
                title="**Error**",
                description=f"50文字以下の単語のみ登録できます。",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return
        if await update_private_dict(ctx.guild.id, surface, pronunciation) is not True:
            embed = discord.Embed(
                title="**Error**",
                description=f"登録数の上限に達しました。(サポートサーバーへお問い合わせください。)",
                color=discord.Colour.brand_red(),
            )
            await ctx.respond(embed=embed)
            return

        try:
            async with aiofiles.open(voice_path + "/" + file_name,
                                     mode='wb') as f:
                await f.write(wav_bytes)
        except ReadTimeout:
            return


        embed = discord.Embed(
            title="**Add Dict**",
            description=f"辞書に音声を登録しました。",
            color=discord.Colour.brand_green(),
        )
        embed.add_field(name="surface", value=surface)
        embed.add_field(name="pronunciation", value=audio_file.url)
        await ctx.respond(embed=embed)
        return


    if len(surface) > 50 or len(pronunciation) > 50:
        embed = discord.Embed(
            title="**Error**",
            description=f"50文字以下の単語のみ登録できます。",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    if await update_private_dict(ctx.guild.id, surface, pronunciation) is not True:
        embed = discord.Embed(
            title="**Error**",
            description=f"登録数の上限に達しました。(サポートサーバーへお問い合わせください。)",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    embed = discord.Embed(
        title="**Add Dict**",
        description=f"辞書に単語を登録しました。",
        color=discord.Colour.brand_green(),
    )
    embed.add_field(name="surface", value=surface)
    embed.add_field(name="pronunciation", value=pronunciation)
    await ctx.respond(embed=embed)


async def deletedict_local(ctx, surface):
    print(surface)
    await delete_private_dict(ctx.guild.id, surface)
    embed = discord.Embed(
        title="**Delete Dict**",
        description=f"辞書から単語を削除しました。",
        color=discord.Colour.brand_red(),
    )
    embed.add_field(name="surface", value=surface)

    await ctx.respond(embed=embed)


async def showdict_local(ctx):
    embed = discord.Embed(
        title="**Show Dict**",
        description=f"辞書の内容を表示します。",
        color=discord.Colour.brand_green(),
    )
    try:
        json_file = discord.File(user_dict_loc + "/" + f"{ctx.guild.id}.json")
    except:
        embed.description = "辞書は設定されていません。"
        await ctx.respond(embed=embed)
        return

    await ctx.respond(embed=embed, file=json_file)


@bot.slash_command(name="mute", description="読み上げミュートの設定/解除/一覧(manage_messages権限のみ)",
                   default_member_permissions=discord.Permissions(manage_messages=True))
@discord.commands.default_permissions(manage_messages=True)
async def mute_cmd_entry(ctx,
                         action: discord.Option(str, description="操作", choices=[
                             discord.OptionChoice(name="ミュート(add)", value="add"),
                             discord.OptionChoice(name="解除(remove)", value="remove"),
                             discord.OptionChoice(name="一覧(list)", value="list"),
                         ]),
                         target: discord.Option(discord.Member, description="対象メンバー(add/remove時)", required=False)):
    if action == "list":
        await showmute(ctx)
        return
    if target is None:
        embed = discord.Embed(title="Error", description="targetを指定してください。",
                              color=discord.Colour.brand_red())
        await ctx.respond(embed=embed)
        return
    if action == "remove":
        await unmute(ctx, target)
        return
    await mute(ctx, target)


async def mute(ctx, target):
    mute_list = await getdatabase(ctx.guild.id, "mute_list", [], "guild")
    if target.id in mute_list:
        embed = discord.Embed(
            title="**Error**",
            description=f"すでにミュートされています",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    elif len(mute_list) >= 25:
        embed = discord.Embed(
            title="**Error**",
            description=f"ミュート登録数上限に達しました",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    mute_list.append(target.id)
    await setdatabase(ctx.guild.id, "mute_list", mute_list, "guild")
    embed = discord.Embed(
        title="**Success**",
        description=f"{target.name}をミュートしました",
        color=discord.Colour.brand_green(),
    )
    await ctx.respond(embed=embed)


async def unmute(ctx, target):
    mute_list = await getdatabase(ctx.guild.id, "mute_list", [], "guild")
    if target.id not in mute_list:
        embed = discord.Embed(
            title="**Error**",
            description=f"すでにミュートされていません",
            color=discord.Colour.brand_red(),
        )
        await ctx.respond(embed=embed)
        return
    mute_list.remove(target.id)
    await setdatabase(ctx.guild.id, "mute_list", mute_list, "guild")
    embed = discord.Embed(
        title="**Success**",
        description=f"{target.name}のミュートを解除しました",
        color=discord.Colour.brand_green(),
    )
    await ctx.respond(embed=embed)


async def showmute(ctx):
    mute_list = await getdatabase(ctx.guild.id, "mute_list", [], "guild")
    list_text = ""
    for mute_id in mute_list:
        mute_member = ctx.guild.get_member(mute_id)
        if mute_member is None:
            continue
        list_text += f"{mute_member.mention}, "
    embed = discord.Embed(
        title="**ミュート一覧**",
        description=f"{list_text}\n計{len(mute_list)}ユーザー",
        color=discord.Colour.brand_green(),
    )
    await ctx.respond(embed=embed)

def is_valid_regex(pattern: str) -> bool:
    if len(pattern) <= 0:
        return False
    try:
        re2.compile(pattern)
        return True
    except re2.error:
        print(pattern)
        return False

async def henkan_private_dict(server_id, source, is_premium=False):
    path = user_dict_loc + "/" + f"{server_id}.json"
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = None
    cached = _private_dict_cache.get(server_id)
    if cached is None or cached[0] != mtime:
        try:
            with open(path, "r", encoding='utf-8') as f:
                _private_dict_cache[server_id] = (mtime, json.load(f))
        except:
            _private_dict_cache[server_id] = (mtime, {})
        if len(_private_dict_cache) > _PRIVATE_DICT_CACHE_MAX:
            _private_dict_cache.popitem(last=False)
    else:
        _private_dict_cache.move_to_end(server_id)
    json_data = _private_dict_cache[server_id][1]
    source = toLowerCase(source)
    dict_data = sorted(json_data.keys(), key=len)
    dict_data.reverse()
    limit = text_limit_100 + 50
    output = ""

    split_1 = source.split("#%&$")

    for split_num in range(len(split_1)):
        split_text = split_1[split_num]
        if split_num%2 != 0:
            output += f"#%&${split_text}#%&$"
            continue
        for k in dict_data:
            value = str(json_data[k])
            if value.startswith("#%&$"):
                if is_premium and k.startswith('/') and k.endswith('/') and len(k) >= 3:
                    try:
                        split_text = re2.sub(k[1:-1], value, split_text).encode("latin1").decode("utf-8")
                    except Exception:
                        pass
                else:
                    split_text = split_text.replace(k, value)
                if len(split_text) > limit:
                    split_text = split_text[:(text_limit_100 + 50)]
        output += split_text

    spilit_2 = output.split("#%&$")
    output = ""

    for split_num in range(len(spilit_2)):
        split_text = spilit_2[split_num]
        if split_num % 2 != 0:
            output += f"#%&${split_text}#%&$"
            continue
        for k in dict_data:
            value = str(json_data[k])
            if value.startswith("#%&$"):
                continue
            if is_premium and k.startswith('/') and k.endswith('/') and len(k) >= 3:
                try:
                    split_text = re2.sub(k[1:-1], value, split_text).encode("latin1").decode("utf-8")
                except Exception:
                    pass
            else:
                split_text = split_text.replace(k, value)
            if len(split_text) > limit:
                split_text = split_text[:(text_limit_100 + 50)]
        output += split_text
    return output


async def update_private_dict(server_id, source, kana):
    _private_dict_cache.pop(server_id, None)
    try:
        with open(user_dict_loc + "/" + f"{server_id}.json", "r",
                  encoding='utf-8') as f:
            json_data = json.load(f)
    except:
        json_data = {}
    if len(json_data) > 1000:
        return False
    json_data[toLowerCase(source)] = kana
    sorted_json_data = json_data
    with open(user_dict_loc + "/" + f"{server_id}.json", 'wt',
              encoding='utf-8') as f:
        json.dump(sorted_json_data, f, ensure_ascii=False)
    return True


async def delete_private_dict(server_id, source):
    _private_dict_cache.pop(server_id, None)
    try:
        with open(user_dict_loc + "/" + f"{server_id}.json", "r",
                  encoding='utf-8') as f:
            json_data = json.load(f)
    except:
        json_data = {}
    pop_yomi  = json_data.pop(toLowerCase(source))

    # ファイル削除
    split_output = pop_yomi.split("#%&$")
    print(split_output)
    for i in range(len(split_output)):
        split_text = split_output[i].replace("/", "")
        voice_path = (f"{user_dict_loc}/audio_data"
                      f"/{server_id}/{split_text}")
        if split_text.endswith(".wav") and os.path.isfile(voice_path):
            os.remove(voice_path)

    sorted_json_data = json_data
    with open(user_dict_loc + "/" + f"{server_id}.json", 'wt',
              encoding='utf-8') as f:
        json.dump(sorted_json_data, f, ensure_ascii=False)


_guild_setting_cache = {}


async def update_guild_setting(server_id, setting, value):
    path = os.path.dirname(os.path.abspath(__file__)) + f"/guild_setting/{server_id}.json"
    setting_dict = _guild_setting_cache.get(server_id)
    if setting_dict is None:
        try:
            async with aiofiles.open(path, "r", encoding='utf-8') as f:
                setting_dict = json.loads(await f.read())
        except:
            setting_dict = {}
    setting_dict[setting] = value
    async with aiofiles.open(path, 'wt', encoding='utf-8') as f:
        await f.write(json.dumps(setting_dict, ensure_ascii=False))
    _guild_setting_cache[server_id] = setting_dict


async def get_guild_setting(server_id):
    cached = _guild_setting_cache.get(server_id)
    if cached is not None:
        return cached
    try:
        async with aiofiles.open(
                os.path.dirname(os.path.abspath(__file__)) + f"/guild_setting/{server_id}.json",
                "r", encoding='utf-8') as f:
            setting_dict = json.loads(await f.read())
    except:
        setting_dict = {}
    _guild_setting_cache[server_id] = setting_dict
    return setting_dict


def toLowerCase(text):
    text = unicodedata.normalize('NFKC', text)
    text = text.lower()
    return text


AQUES_FREE_NOTE = "無料ユーザーはプレミアムサーバーでのみ利用できます。[プレミアムプラン](https://lenlino.com/?page_id=2510)"


async def can_use_voice(voice_id, user_id, guild_id):
    """COEIROINK・Aivisはプレミアムユーザーのみ、AquesTalkはプレミアムサーバーなら誰でも使える"""
    voice_id = int(voice_id)
    if voice_id < 1000 or 2000 <= voice_id < 4000 or 6000 <= voice_id < 7000:
        return True
    if str(user_id) in premium_user_list:
        return True
    if 4000 <= voice_id < 5000 and guild_id is not None:
        return guild_id in premium_server_list or await is_premium_check(guild_id, 100)
    return False


async def is_premium_check(id, value):
    id_str = str(id)
    is_check = False
    if 100 >= value > 0:
        is_check = id_str in premium_user_list or id_str in premium_server_list_300 or id_str in premium_server_list_500 or id_str in premium_server_list_1000
    elif 300 >= value > 100:
        is_check = id_str in premium_server_list_300 or id_str in premium_server_list_500 or id_str in premium_server_list_1000
    elif 500 >= value > 300:
        is_check = id_str in premium_server_list_500 or id_str in premium_server_list_1000
    elif 1000 >= value > 500:
        is_check = id_str in premium_server_list_1000
    if is_check is False and id in premium_guild_dict:
        is_check = premium_guild_dict[id] >= value

    if is_check is False and id not in non_premium_user:
        guild_premium_user_id = int(await getdatabase(id, "premium_user", 0, "guild"))
        if guild_premium_user_id != 0:
            is_check = await is_premium_check(guild_premium_user_id, value)
            if is_check is True:
                add_premium_user(id, value)
        else:
            non_premium_user.append(id)

    if is_check is False and id in premium_guild_dict:
        if premium_guild_dict.get(id) >= value:
            is_check = True

    '''elif id not in non_premium_user and value > 0:
        non_premium_user.append(id)
        for d in stripe.Subscription.search(limit=100,
                                            query=f"status:'active' AND -metadata['discord_user_id']:{id}").auto_paging_iter():
            add_premium_user(id, value)
            return d["plan"]["amount"] > value'''
    return is_check


# 地震情報WebSocket
async def connect_websocket():
    if EEW_WEBHOOK_URL is None:
        return
    async for websocket in websockets.connect(EEW_WEBHOOK_URL):
        try:
            eew_dict = json.loads(await websocket.recv())
            if eew_dict["code"] == 556:

                prefs = []
                prefs_str = ""
                is_first = True
                for area in eew_dict["areas"]:
                    pref = area["pref"]
                    if pref in prefs:
                        continue
                    prefs.append(pref)
                    if is_first:
                        is_first = False
                        prefs_str += pref
                    else:
                        prefs_str += f"、{pref}"

                print(prefs)
                embed = discord.Embed(
                    title="**緊急地震速報（警報）**",
                    description=f"{prefs_str}\n\n以上の地域で震度4以上の揺れが予測されます\n\n"
                                f"[Yahoo地震情報](https://typhoon.yahoo.co.jp/weather/jp/earthquake/) | "
                                f"[Youtube地震情報配信](https://www.youtube.com/watch?v=HXGANE2pRrA)",
                    color=discord.Colour.brand_red(),
                )
                embed.set_thumbnail(url="https://free-icons.net/wp-content/uploads/2020/09/symbol018.png")
                embed.set_footer(text="気象庁の情報を利用")
                logger.info(prefs_str)
                for guild_id in premium_server_list:
                    guild = bot.get_guild(guild_id)
                    if guild is None:
                        logger.error(f"Could not find guild with ID {guild_id}")
                        continue

                    if await getdatabase(guild.id, "is_eew", True, "guild"):
                        try:
                            channel_id = vclist.get(guild.id)
                            if channel_id is None:
                                logger.error(f"No text channel ID found for guild {guild.id}")
                                continue

                            channel = guild.get_channel(channel_id)
                            if channel is None:
                                logger.error(f"Could not find channel with ID {channel_id} in guild {guild.id}")
                                continue

                            await channel.send(embed=embed)
                        except Exception as e:
                            logger.error(f"Error sending earthquake notification: {e}")
                            pass
                        await add_yomiage_queue(guild.me, guild, f"緊急地震速報　{prefs_str}")

                # check_count_idがNoneの場合のみ、特定のチャンネルにも送信
                if check_count_id is None:
                    try:
                        eew_channel = bot.get_channel(888053573051629630)
                        if eew_channel:
                            await eew_channel.send(embed=embed)
                            logger.info(f"緊急地震速報を特定チャンネル(888053573051629630)に送信しました")
                        else:
                            logger.error(f"チャンネルID 888053573051629630 が見つかりません")
                    except Exception as e:
                        logger.error(f"特定チャンネルへの地震速報送信エラー: {e}")

        except websockets.ConnectionClosed as e:
            logger.error(e)
            continue

@tasks.loop(time=datetime.time(hour=9, minute=0, second=0,
                               tzinfo=datetime.timezone(datetime.timedelta(hours=+9), 'JST')))
async def auto_restart():
    # 水曜日（weekday=2）のみ実行
    if datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=+9), 'JST')).weekday() == 2:
        await stop("ずんだもんの定期再起動を行います（毎週水曜日9:00）")

if __name__ == '__main__':
    sys.modules['main'] = sys.modules['__main__']
    bot.loop.create_task(init_loop())
    bot.load_extension('commands.SetAlarmCommand')
    bot.run(token)

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
