import asyncio
import websockets
import json
import pyfiglet
from colorama import Fore, Style, init
import os


os.system('cls' if os.name == 'nt' else 'clear')
init(autoreset=True)

print(Fore.GREEN + Style.BRIGHT + pyfiglet.figlet_format("KHUC TUNG", wth=200))
print(Fore.CYAN + "                         treo room by @ktung.dev")

TOKEN_FILE = "token.txt"


async def update_voice_state(ws, guild_id, channel_id, mic, deaf, video, stream_key=None):
    """Gửi voice state update với trạng thái mới"""
    payload = {
        "op": 4,
        "d": {
            "guild_id": guild_id,
            "channel_id": channel_id,
            "self_mute": not mic,  
            "self_deaf": not deaf,     
            "self_video": not video
        }
    }
    await ws.send(json.dumps(payload))
    

async def start_stream(ws, guild_id, channel_id, user_id):
    """Bật stream màn hình"""
    go_live = {
        "op": 18,
        "d": {
            "type": "guild",
            "guild_id": guild_id,
            "channel_id": channel_id,
            "preferred_region": None,
            "stream_key": f"guild:{guild_id}:{channel_id}:{user_id}"
        }
    }
    await ws.send(json.dumps(go_live))
    print(f"{Fore.RED}[ Khuc Tung ] Bật STREAM màn hình")

async def keep_alive(ws, heartbeat_interval):
    """Heartbeat để giữ kết nối"""
    while True:
        try:
            await asyncio.sleep(heartbeat_interval)
            await ws.send(json.dumps({"op": 1, "d": None}))
        except:
            break

class TokenController:
    def __init__(self, token, guild_id, channel_id, mic, deaf, video, stream):
        self.token = token
        self.guild_id = guild_id
        self.channel_id = channel_id
        self.mic = mic
        self.deaf = deaf
        self.video = video
        self.stream = stream
        self.ws = None
        self.user_id = None
        self.task = None

    async def connect(self):
        url = "wss://gateway.discord.gg/?v=10&encoding=json"
        while True:
            try:
                async with websockets.connect(url, max_size=None) as ws:
                    self.ws = ws
                    hello = json.loads(await ws.recv())
                    heartbeat_interval = hello["d"]["heartbeat_interval"] / 1000
                    asyncio.create_task(keep_alive(ws, heartbeat_interval))

                    # Identify
                    identify = {
                        "op": 2,
                        "d": {
                            "token": self.token,
                            "properties": {"$os": "windows", "$browser": "chrome", "$device": "pc"},
                            "intents": 513
                        }
                    }
                    await ws.send(json.dumps(identify))

                    # Lấy user_id
                    while True:
                        event = json.loads(await ws.recv())
                        if event.get("t") == "READY":
                            self.user_id = event["d"]["user"]["id"]
                            break

                    short_token = self.token[-6:]
                    print(f"{Fore.BLUE}[...{short_token}] Kết nối thành công | UserID: {self.user_id}")

                    # Join voice với trạng thái ban đầu
                    await update_voice_state(ws, self.guild_id, self.channel_id, self.mic, self.deaf, self.video)

                    # Nếu bật stream thì gửi ngay
                    if self.stream and self.user_id:
                        await asyncio.sleep(2)
                        await start_stream(ws, self.guild_id, self.channel_id, self.user_id)

                    # Giữ kết nối
                    while True:
                        await ws.recv()

            except Exception as e:
                short_token = self.token[-6:]
                print(f"{Fore.RED}[{short_token}] Lỗi: {e} | Reconnect 5s...")
                await asyncio.sleep(5)

async def main():
    # Input server + channel
    guild_id = input(Fore.RED + Style.BRIGHT + " Server ID: ").strip()
    channel_id = input(Fore.YELLOW + Style.BRIGHT + " Voice Channel ID: ").strip()

    # Config từ bàn phím (y/n)
    print(f"\n{Fore.CYAN}Cài đặt treo room")
    mic = input(Fore.GREEN + "bật mic (y/n): ").strip().lower() == 'y'
    loa = input(Fore.GREEN + "bật loa (y/n): ").strip().lower() == 'y'  
    cam = input(Fore.GREEN + "bật camera (y/n): ").strip().lower() == 'y'
    stream = input(Fore.GREEN + "stream (y/n): ").strip().lower() == 'y'

    print(f"\n{Fore.YELLOW}Cấu hình: mic = {mic} | loa = {loa} | camera = {cam} | stream = {stream}")

    
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            tokens = [line.strip() for line in f if line.strip()]
    except:
        print(f"{Fore.RED}Không đọc được {TOKEN_FILE}")
        input("Nhấn Enter thoát...")
        return

    if not tokens:
        print(f"{Fore.RED}File token rỗng!")
        return

    print(f"\n{Fore.CYAN} Tìm thấy {len(tokens)} token. Đang kết nối ...")

    # Treo room trước
    

    # Tạo controllers và chạy
    controllers = []
    tasks = []
    for token in tokens:
        controller = TokenController(token, guild_id, channel_id, mic, loa, cam, stream)
        controllers.append(controller)
        tasks.append(controller.connect())

    
    

    await asyncio.gather(*tasks, return_exceptions=True)

if __name__ == "__main__":
    
    asyncio.run(main())
    
