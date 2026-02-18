global asset
global lich_su
global stats
global data_socket
global ai_predictor
global last_game_data
import random
import time
import json
import threading
import time
import websocket
import requests
import math
import os
from colorama import init, Fore
from rich.console import Console
from rich.live import Live
from rich.table import Table
from rich.layout import Layout
from rich.panel import Panel
from rich.box import HEAVY, ROUNDED
from collections import deque
from rich.style import Style
from datetime import datetime

do = "\033[1;31m"
luc = "\033[1;32m"
vang = "\033[1;33m"
trang = "\033[1;37m"
tim = "\033[1;35m"
xanh = "\033[1;36m"
hong = '\x1b[1;95m'
xnhac = '\x1b[1;96m'
thanh = "[LT-Tool]"
def thanhngang(n=60):
    print("─" * n)

def gradient_tutu(text):
    def rgb_to_ansi(r, g, b):
        return f"\033[38;2;{r};{g};{b}m"

    # Thứ tự mới: Magenta → Cyan → Yellow
    start_color = (255, 0, 255)    # Magenta
    mid_color   = (0, 255, 255)    # Cyan
    end_color   = (255, 255, 0)    # Yellow

    steps = len(text)
    result = ""

    for i, char in enumerate(text):
        t = i / (steps - 1 if steps > 1 else 1)

        if t < 0.5:
            t2 = t / 0.5
            r = int(start_color[0] + (mid_color[0] - start_color[0]) * t2)
            g = int(start_color[1] + (mid_color[1] - start_color[1]) * t2)
            b = int(start_color[2] + (mid_color[2] - start_color[2]) * t2)
        else:
            t2 = (t - 0.5) / 0.5
            r = int(mid_color[0] + (end_color[0] - mid_color[0]) * t2)
            g = int(mid_color[1] + (end_color[1] - mid_color[1]) * t2)
            b = int(mid_color[2] + (end_color[2] - mid_color[2]) * t2)

        result += rgb_to_ansi(r, g, b) + char

    return result + "\033[0m"
init(autoreset=True)

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    clear()
    RESET = "\033[0m"
    BOLD  = "\033[1m"

    C1 = "\033[38;5;51m"
    C2 = "\033[38;5;75m"
    C3 = "\033[38;5;99m"
    C4 = "\033[38;5;129m"
    C5 = "\033[38;5;196m"

    logo = f"""{BOLD}
{C1}████████╗██╗          ████████╗ ██████╗  ██████╗ ██╗
{C2}╚══██╔══╝██║          ╚══██╔══╝██╔═══██╗██╔═══██╗██║
{C3}   ██║   ██║             ██║   ██║   ██║██║   ██║██║
{C4}   ██║   ██║             ██║   ██║   ██║██║   ██║██║
{C5}   ██║   ███████╗        ██║   ╚██████╔╝╚██████╔╝███████╗
{C5}   ╚═╝   ╚══════╝        ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝{RESET}"""

    print(logo)
    thanhngang(65)
    print(gradient_tutu("[</>] CHÚC ANH EM CHẠY TOOL VUI VẺ VÀ KIẾM ĐƯỢC NHIỀU TIỀN"))
    print(gradient_tutu("[</>] BOX ZALO : https://zalo.me/g/buxmoo796"))
    print(gradient_tutu("[</>] ZALO CÁ NHÂN : 0352816362"))
    print(gradient_tutu("[</>] WEBSITE FB CỔ SCAN : https://betammo.site/client/home"))
    thanhngang(65)

init()
console = Console()
lock = threading.Lock()
def prints(r, g, b, text='text', end='\n'):
    print(f'[38;2;{r};{g};{b}m{text}[0m', end=end)
class AIRoomPredictor:
    def __init__(self, memory_size=100, learning_rate=0.2, decay_rate=0.01):
        self.memory_size = memory_size
        self.learning_rate = learning_rate
        self.decay_rate = decay_rate
        self.q_table = {'bet_amount': [0.3] * 8, 'user_count': [0.2] * 8, 'history_safe': [0.25] * 8, 'recent_killed': [0.25] * 8, 'room_score': [0.0] * 8}
        self.ai_history = deque(maxlen=memory_size)
        self.room_stats = {i: {'safe': 0, 'killed': 0, 'total': 0, 'last_safe': 0, 'consecutive_safe': 0, 'consecutive_killed': 0} for i in range(1, 9)}
        self.recent_choices = deque(maxlen=20)
        self.epsilon = 0.15
        self.epsilon_decay = 0.995
        self.epsilon_min = 0.05
        self.gamma = 0.9
        self.model_file = 'ai_model_weights.json'
        self.load_model()
    def _normalize_minmax(self, values):
        """Chuẩn hóa Min-Max về [0,1]"""
        if not values or all((v == values[0] for v in values)):
            return [0.5] * len(values)
        else:
            min_val = min(values)
            max_val = max(values)
            if max_val == min_val:
                return [0.5] * len(values)
            else:
                return [(v - min_val) / (max_val - min_val) for v in values]
    def _normalize_log(self, values):
        """Chuẩn hóa logarit để xử lý giá trị lệch phân phối"""
        log_values = [math.log(1 + max(0, v)) for v in values]
        return self._normalize_minmax(log_values)
    def _softmax_with_temperature(self, x, temperature=1.0):
        if not x or all((v == x[0] for v in x)):
            return [0.125] * 8
        else:
            temp = temperature * (1 + self.epsilon)
            max_x = max(x)
            e_x = [math.exp((val - max_x) / temp) for val in x]
            sum_e_x = sum(e_x)
            if sum_e_x == 0:
                return [0.125] * 8
            else:
                return [val / sum_e_x for val in e_x]
    def extract_features(self, data, history_list):
        bet_amounts = [0.0] * 8
        user_counts = [0] * 8
        for room in data.get('rooms', []):
            room_id = room.get('room_id')
            if 1 <= room_id <= 8:
                    idx = room_id - 1
                    bet_amounts[idx] = room.get('total_bet_amount', 0.0)
                    user_counts[idx] = room.get('user_cnt', 0)
        features = {'bet_amount': [0.0] * 8, 'user_count': [0.0] * 8, 'history_safe': [0.0] * 8, 'recent_killed': [0.0] * 8, 'room_score': [0.0] * 8}
        norm_bet = self._normalize_log(bet_amounts)
        features['bet_amount'] = [1 - v for v in norm_bet]
        norm_user = self._normalize_log(user_counts)
        features['user_count'] = [1 - v for v in norm_user]
        if history_list:
            recent = list(history_list)[:min(20, len(history_list))]
            safe_counts = [0] * 8
            killed_counts = [0] * 8
            weighted_safe = [0.0] * 8
            for i, entry in enumerate(recent):
                weight = 1.0 / (i + 1)
                if 'killed_room' in entry and 'my_room' in entry:
                        my_room_idx = entry.get('my_room', 0) - 1
                        killed_idx = entry['killed_room'] - 1
                        if 0 <= my_room_idx < 8 and (not entry.get('thua', True)):
                                    safe_counts[my_room_idx] += 1
                                    weighted_safe[my_room_idx] += weight
                        if 0 <= killed_idx < 8:
                                killed_counts[killed_idx] += 1
            if max(weighted_safe) > 0:
                features['history_safe'] = self._normalize_minmax(weighted_safe)
            else:
                features['history_safe'] = [0.5] * 8
            if max(killed_counts) > 0:
                norm_killed = self._normalize_minmax(killed_counts)
                features['recent_killed'] = [1 - v for v in norm_killed]
            else:
                features['recent_killed'] = [0.5] * 8
        for room_id in range(1, 9):
            idx = room_id - 1
            stat = self.room_stats[room_id]
            if stat['total'] > 0:
                win_rate = stat['safe'] / stat['total']
                streak_bonus = min(stat['consecutive_safe'] * 0.1, 0.3)
                streak_penalty = min(stat['consecutive_killed'] * 0.15, 0.4)
                time_bonus = min(stat['last_safe'] * 0.02, 0.2)
                score = win_rate + streak_bonus - streak_penalty + time_bonus
                features['room_score'][idx] = max(0, min(1, score))
            else:
                features['room_score'][idx] = 0.5
        return features
    def _calculate_diversity_bonus(self, room_id):
        if not self.recent_choices:
            return 0.2
        else:
            count = self.recent_choices.count(room_id)
            recent_5 = list(self.recent_choices)[:5]
            count_recent_5 = recent_5.count(room_id)
            if count_recent_5 >= 3:
                return (-0.5)
            else:
                if count_recent_5 >= 2:
                    return (-0.3)
                else:
                    if count >= 5:
                        return (-0.2)
                    else:
                        if count >= 3:
                            return (-0.1)
                        else:
                            return 0.1
    def predict_room(self, data, history_list):
        """Dự đoán phòng an toàn với khả năng phân tán thông minh"""
        features = self.extract_features(data, history_list)
        q_values = [0.0] * 8
        for feature_name, feature_values in features.items():
            weights = self.q_table[feature_name]
            for i in range(8):
                q_values[i] += feature_values[i] * weights[i]
        for i in range(8):
            diversity_bonus = self._calculate_diversity_bonus(i + 1)
            q_values[i] += diversity_bonus
        if random.random() < self.epsilon:
            user_counts = [room.get('user_cnt', 0) for room in data.get('rooms', [])]
            if user_counts:
                inv_counts = [1.0 / (c + 1) for c in user_counts]
                total = sum(inv_counts)
                probs = [c / total for c in inv_counts]
                chosen_idx = random.choices(range(len(probs)), weights=probs)[0]
                chosen_room = chosen_idx + 1
            else:
                chosen_room = random.randint(1, 8)
            self._log_prediction([0.125] * 8, chosen_room, mode='EXPLORE')
        else:
            noise = [random.uniform((-0.02), 0.02) for _ in range(8)]
            q_values_noisy = [q_values[i] + noise[i] for i in range(8)]
            probabilities = self._softmax_with_temperature(q_values_noisy, temperature=1.0)
            chosen_idx = random.choices(range(8), weights=probabilities)[0]
            chosen_room = chosen_idx + 1
            self._log_prediction(probabilities, chosen_room, mode='EXPLOIT')
        self.recent_choices.append(chosen_room)
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        return chosen_room
    def update_weights(self, data, history_list, chosen_room, result, killed_room):
        self.ai_history.append({'chosen_room': chosen_room, 'result': result, 'killed_room': killed_room, 'timestamp': datetime.now().isoformat(), 'epsilon': self.epsilon})
        chosen_idx = chosen_room - 1
        killed_idx = killed_room - 1
        if chosen_room in self.room_stats:
            stat = self.room_stats[chosen_room]
            stat['total'] += 1
            if result:
                stat['safe'] += 1
                stat['consecutive_safe'] += 1
                stat['consecutive_killed'] = 0
                stat['last_safe'] = 0
            else:
                stat['killed'] += 1
                stat['consecutive_killed'] += 1
                stat['consecutive_safe'] = 0
        for room_id in range(1, 9):
            if room_id!= chosen_room:
                self.room_stats[room_id]['last_safe'] += 1
        if killed_room in self.room_stats:
            self.room_stats[killed_room]['killed'] += 1
            self.room_stats[killed_room]['last_safe'] = 0
        features = self.extract_features(data, history_list)
        if result:
            reward = 1.0
            diversity_bonus = self._calculate_diversity_bonus(chosen_room)
            reward += max(0, diversity_bonus) * 0.5
        else:
            reward = (-1.0)
        for feature_name in features:
            current_q = self.q_table[feature_name][chosen_idx]
            feature_value = features[feature_name][chosen_idx]
            max_future_q = max(self.q_table[feature_name])
            td_target = reward + self.gamma * max_future_q
            td_error = td_target - current_q
            self.q_table[feature_name][chosen_idx] += self.learning_rate * td_error * feature_value
            for i in range(8):
                if i == chosen_idx:
                    continue
                else:
                    feature_val = features[feature_name][i]
                    if i == killed_idx:
                        self.q_table[feature_name][i] -= self.learning_rate * 0.3 * feature_val
                    else:
                        if result:
                            self.q_table[feature_name][i] += self.learning_rate * 0.1 * feature_val
            self.q_table[feature_name][i] *= 1 - self.decay_rate
        for feature_name in self.q_table:
            self.q_table[feature_name] = [max((-2.0), min(2.0, w)) for w in self.q_table[feature_name]]
        if len(self.ai_history) % 10 == 0:
            self.save_model()
    def save_model(self):
        try:
            model_data = {
                "q_table": self.q_table,
                "room_stats": self.room_stats,
                "history_count": len(self.ai_history),
                "learning_rate": self.learning_rate,
                "decay_rate": self.decay_rate,
                "epsilon": self.epsilon,
                "gamma": self.gamma,
            }
            with open(self.model_file, "w", encoding="utf-8") as f:
                json.dump(model_data, f, indent=2)
        except Exception as e:
            print(f"[AI] Lỗi lưu model: {e}")
    def load_model(self):
        """Load model từ file"""
        try:
            with open(self.model_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            self.q_table = model_data['q_table']
            self.room_stats = {int(k): v for k, v in model_data['room_stats'].items()}
            self.learning_rate = model_data.get('learning_rate', 0.2)
            self.decay_rate = model_data.get('decay_rate', 0.01)
            self.epsilon = model_data.get('epsilon', 0.15)
            self.gamma = model_data.get('gamma', 0.9)
            print(f"Đã load model (đã học {model_data['history_count']} ván)")
            print(f'  LR: {self.learning_rate}, Decay: {self.decay_rate}, Epsilon: {self.epsilon:.3f}')
        except FileNotFoundError:
            print('Khởi tạo model AI mới với Q-Learning')
        except Exception as e:
            return None
    def get_stats(self):
        """Lấy thống kê hiệu suất"""
        total_games = sum((stat['total'] for stat in self.room_stats.values()))
        total_learned = len(self.ai_history)
        safe_learned = sum((1 for entry in self.ai_history if entry['result']))
        win_rate = safe_learned / total_learned * 100 if total_learned > 0 else 0
        room_distribution = {}
        for room_id in range(1, 9):
            room_distribution[room_id] = self.room_stats[room_id]['total']
        return {'total_games': total_games, 'win_rate': win_rate, 'room_stats': self.room_stats, 'learned_patterns': total_learned, 'epsilon': self.epsilon, 'room_distribution': room_distribution}
    def _log_prediction(self, probabilities, chosen_room, mode='EXPLOIT'):
        """Log dự đoán cho debug"""
        prob_str = ', '.join([f'P{i + 1}:{probabilities[i]:.2f}' for i in range(8)])
ai_predictor = AIRoomPredictor(memory_size=100, learning_rate=0.2, decay_rate=0.01)
def chon_phong_ai(data, history_list):
    """\n    Sử dụng AI để chọn phòng\n    """
    return ai_predictor.predict_room(data, history_list)
history = deque(maxlen=50)
data_socket = {'out_socket': True, 'start_game': False, 'asset_type': '', 'issue_id': 0, 'rooms': [], 'count_down': 9999, 'my_room': 0, 'my_bet_amount': (-1), 'user_id': 0, 'tong_loi': 0, 'so_ki_win': 0, 'so_ki_thua': 0, 'streak': 0, 'max_streak': 0, 'lose_streak': 0, 'max_lose_streak': 0, 'start_issue_id': (-1), 'tongsovan': 0}
stats = {'tong_loi': 0, 'so_ki_win': 0, 'so_ki_thua': 0, 'streak': 0, 'max_streak': 0, 'lose_streak': 0, 'max_lose_streak': 0}
delayx = 0
asset = {'BUILD': 0, 'USDT': 0, 'WORLD': 0}
user_data = {}
lich_su = []
contacts = [('Admin', 'Lê Tuấn '), ('box', 'https://zalo.me/g/buxmoo796'), ('Website Fb Cổ Scan', 'https://betammo.site/')]
room_names = {1: 'Nhà kho', 2: 'Phòng họp', 3: 'Phòng Giám đốc', 4: 'Phòng trò chuyện', 5: 'Phòng Giám sát', 6: 'Văn phòng', 7: 'Phòng Tài Vụ', 8: 'Phòng Nhân sự'}
logs = deque(maxlen=15)
last_game_data = {'data': None, 'my_room': 0}
def add_log(message):
    try:
        with lock:
            logs.appendleft(f"[{time.strftime('%H:%M:%S')}] {message}")
        return
    except Exception:
        print(f"[{time.strftime('%H:%M:%S')}] {message}")
def user_asset():
    global asset
    try:
        headers = {
            'accept': '*/*',
            'accept-language': 'vi,en;q=0.9',
            'cache-control': 'no-cache',
            'country-code': 'vn',
            'origin': 'https://xworld.info',
            'pragma': 'no-cache',
            'priority': 'u=1, i',
            'referer': 'https://xworld.info/',
            'sec-ch-ua': '"Google Chrome";v="137", "Chromium";v="137", "Not/A)Brand";v="24"',
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Android"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'cross-site',
            'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36',
            'user-id': str(user_data.get('user_id', 0)),
            'user-login': 'login_v2',
            'user-secret-key': user_data.get('user_secret_key', ''),
            'xb-language': 'vi-VN'
        }

        json_data = {
            'user_id': int(headers['user-id']),
            'source': 'home'
        }

        response = requests.post(
            'https://wallet.3games.io/api/wallet/user_asset',
            headers=headers,
            json=json_data
        ).json()

        asset = {
            'USDT': response['data']['user_asset']['USDT'],
            'WORLD': response['data']['user_asset']['WORLD'],
            'BUILD': response['data']['user_asset']['BUILD']
        }

        return asset

    except Exception as e:
        add_log(f'Lỗi khi lấy số dư: {e}')
        return None


def bet_vth(user_id, user_secretkey, room_id, Coin, bet_amount):
    try:
        headers = {'accept': '*/*', 'accept-language': 'vi,en;q=0.9', 'cache-control': 'no-cache', 'country-code': 'vn', 'origin': 'https://xworld.info', 'pragma': 'no-cache', 'priority': 'u=1, i', 'referer': 'https://xworld.info/', 'sec-ch-ua': '\"Google Chrome\";v=\"137\", \"Chromium\";v=\"137\", \"Not/A)Brand\";v=\"24\"', 'sec-ch-ua-mobile': '?1', 'sec-ch-ua-platform': '\"Android\"', 'sec-fetch-dest': 'empty', 'sec-fetch-mode': 'cors', 'sec-fetch-site': 'cross-site', 'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36', 'user-id': str(user_id), 'user-login': 'login_v2', **{'user-secret-key': user_secretkey, 'xb-language': 'vi-VN'}}
        json_data = {'asset_type': Coin, 'user_id': user_id, 'room_id': room_id, 'bet_amount': float(bet_amount)}
        response = requests.post('https://api.escapemaster.net/escape_game/bet', headers=headers, json=json_data).json()
        if response['code'] == 0 and response['msg'] == 'ok':
            add_log(f'[bold green]✓ Đặt {bet_amount} {Coin} vào phòng {room_id}')
            return True
        else:
            add_log(f"[bold red]✗ Đặt cược thất bại: {response.get('msg', 'Unknown')}")
            return False
    except Exception as e:
        add_log(f'[bold red]✗ Lỗi đặt cược: {e}')
        return False
def tinh_bet_amount():
    ls = sorted(lich_su, key=lambda item: item['issue_id'], reverse=True)
    try:
        return user_data.get('heso', 0) * ls[0]['bet_amount'] if ls[0]['enter_room_id'] == ls[0]['killed_room_id'] else user_data.get('bet_amount0')
    except Exception as e:
        add_log(f'tinh_bet_amount: {e}')
        return user_data.get('bet_amount0')
def kiem_tra_delay():
    if user_data['delay1'] >= 9999:
        return False
    else:
        total_games = data_socket['tongsovan']
        if total_games == 0:
            return False
        else:
            cycle = user_data['delay1'] + user_data['delay2']
            position = total_games % cycle
            if position >= user_data['delay1']:
                return True
            else:
                return False
def check_and_bet():
    while True:
        try:
            if data_socket["out_socket"] == False and data_socket["my_bet_amount"] == 0:
                is_delay = kiem_tra_delay()
                if is_delay:
                    add_log("[bold cyan] Đang tạm nghỉ (delay mode)")
                    time.sleep(5)
                    continue
                bet_amount = tinh_bet_amount()
                room_id = data_socket.get("my_room", random.randint(1, 8))
                if bet_vth(
                    user_data.get("user_id", 0),
                    user_data.get("user_secret_key", ""),
                    room_id,
                    user_data.get("Coin", "BUILD"),
                    bet_amount
                ):
                    time.sleep(10)
            time.sleep(1)
        except Exception as e:
            add_log(f"[bold red]Lỗi check_and_bet: {e}")
            time.sleep(5)
def enter_room(Coin, user_id, user_secret_key, room_id):
    try:
        headers = {
            "accept": "*/*",
            "accept-language": "vi,en;q=0.9",
            "cache-control": "no-cache",
            "country-code": "vn",
            "origin": "https://xworld.info",
            "pragma": "no-cache",
            "priority": "u=1, i",
            "referer": "https://xworld.info/",
            "sec-ch-ua": '"Google Chrome";v="137", "Chromium";v="137", "Not/A)Brand";v="24"',
            "sec-ch-ua-mobile": "?1",
            "sec-ch-ua-platform": '"Android"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "cross-site",
            "user-agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36",
            "user-id": str(user_id),
            "user-login": "login_v2",
            "user-secret-key": user_secret_key,
            "xb-language": "vi-VN",
        }
        json_data = {
            "asset_type": Coin,
            "user_id": int(user_id),
            "room_id": int(room_id),
        }
        response = requests.post(
            "https://api.escapemaster.net/escape_game/enter_room",
            headers=headers,
            json=json_data
        )
        res = response.json()
        if res["code"] == 0 and res["msg"] == "ok":
            return True
        return False
    except Exception:
        return False
def update_stats():
    while True:
        try:
            user_asset()
            stats1 = {
                "tong_loi": 0,
                "so_ki_win": 0,
                "so_ki_thua": 0,
                "streak": 0,
                "max_streak": 0,
                "lose_streak": 0,
                "max_lose_streak": 0,
            }
            local_lich_su = []
            headers = {
                "accept": "*/*",
                "accept-language": "vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5",
                "country-code": "vn",
                "origin": "https://xworld.info",
                "priority": "u=1, i",
                "referer": "https://xworld.info/",
                "sec-ch-ua": '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
                "sec-ch-ua-mobile": "?0",
                "sec-ch-ua-platform": '"Windows"',
                "sec-fetch-dest": "empty",
                "sec-fetch-mode": "cors",
                "sec-fetch-site": "cross-site",
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
                "user-id": str(user_data.get("user_id", 0)),
                "user-login": "login_v2",
                "user-secret-key": user_data.get("user_secret_key", ""),
                "xb-language": "vi-VN",
            }
            params = {
                "asset": user_data.get("Coin", "BUILD"),
                "page": "1",
                "page_size": "50",
            }
            if data_socket["start_issue_id"] == -1:
                time.sleep(30)
                continue
            response = requests.get(
                "https://api.escapemaster.net/escape_game/my_joined",
                params=params,
                headers=headers
            ).json()
            for i in response["data"]["items"]:
                if int(i["issue_id"]) >= int(data_socket["start_issue_id"]):
                    local_lich_su.append(i)
                    lich_su.append(i)
            sorted_local_lich_su = sorted(
                local_lich_su,
                key=lambda x: x["issue_id"]
            )
            for game in sorted_local_lich_su:
                profit = game["award_amount"] - game["bet_amount"]
                stats1["tong_loi"] += profit
                if game["enter_room_id"] == game["killed_room_id"]:
                    stats1["so_ki_thua"] += 1
                    stats1["lose_streak"] += 1
                    stats1["streak"] = 0
                    stats1["max_lose_streak"] = max(
                        stats1["max_lose_streak"],
                        stats1["lose_streak"]
                    )
                else:
                    stats1["so_ki_win"] += 1
                    stats1["streak"] += 1
                    stats1["lose_streak"] = 0
                    stats1["max_streak"] = max(
                        stats1["max_streak"],
                        stats1["streak"]
                    )
            stats.update(stats1)
            time.sleep(5)
        except Exception as e:
            add_log(f"[bold red]Lỗi khi update stats: {e}[/bold red]")
def connect_socket(user_id, user_secret_key, Coin):
    url = "wss://api.escapemaster.net/escape_master/ws"
    headers_ws = [
        "Origin: https://escapemaster.net",
        "Accept-Language: vi,en-US;q=0.9,en;q=0.8",
        "Sec-WebSocket-Extensions: permessage-deflate; client_max_window_bits",
    ]
    payLoad_ws = {
        "msg_type": "handle_enter_game",
        "asset_type": Coin,
        "user_id": int(user_id),
        "user_secret_key": user_secret_key,
    }
    while True:
        try:
            ws = websocket.WebSocket()
            ws.settimeout(15)
            add_log("Đang kết nối WebSocket...")
            ws.connect(url, header=headers_ws)
            ws.send(json.dumps(payLoad_ws))
            add_log("Kết nối WebSocket thành công!")
            time.sleep(1)
            while True:
                msg = ws.recv()
                data = json.loads(msg)
                if "msg_type" not in data:
                    continue
                if data_socket["start_issue_id"] == -1:
                    data_socket["start_issue_id"] = data.get("issue_id", -1)
                msg_type = data["msg_type"]
                if msg_type == "notify_issue_stat":
                    last_game_data["data"] = data
                    chosen_room = chon_phong_ai(data, history)
                    last_game_data["my_room"] = chosen_room
                    enter_room(Coin, user_id, user_secret_key, chosen_room)
                    user_data = data.get("user_data", {})
                    data_socket["user_id"] = user_data.get("user_id", 0)
                    data_socket["my_room"] = user_data.get("room_id", chosen_room)
                    data_socket["my_bet_amount"] = user_data.get("bet_amount", 0)
                    data_socket["issue_id"] = data.get("issue_id", 0)
                    data_socket["out_socket"] = False
                    data_socket["asset_type"] = data.get("asset_type", "")
                    data_socket["rooms"] = data.get("rooms", [])
                elif msg_type == "notify_count_down":
                    data_socket["asset_type"] = data.get("asset_type", "")
                    data_socket["count_down"] = data.get("count_down", 9999)
                elif msg_type == "notify_result":
                    data_socket["tongsovan"] += 1
                    issue_id = data.get("issue_id")
                    killed_room = data.get("killed_room")
                    room_name = room_names.get(killed_room, "N/A")
                    add_log(f"[bold yellow]Kì {issue_id}: Phòng {killed_room} ({room_name}) bị chọn")
                    if (
                        "award_amount" in data
                        and "bet_amount" in data
                        and "is_killed" in data
                    ):
                        history.appendleft(
                            {
                                "issue_id": issue_id,
                                "thua": data["is_killed"],
                                "bet_amount": data["bet_amount"],
                                "killed_room": killed_room,
                                "my_room": last_game_data["my_room"],
                            }
                        )
                        if last_game_data.get("data"):
                            ai_predictor.update_weights(
                                data=last_game_data["data"],
                                history_list=history,
                                chosen_room=last_game_data["my_room"],
                                result=not data["is_killed"],
                                killed_room=killed_room,
                            )
                        profit = data["award_amount"] - data["bet_amount"]
                        data_socket["tong_loi"] += profit
                        if data["is_killed"] is False:
                            data_socket["so_ki_win"] += 1
                            data_socket["streak"] += 1
                            data_socket["max_streak"] = max(
                                data_socket["max_streak"], data_socket["streak"]
                            )
                            data_socket["lose_streak"] = 0
                            text = f"[bold green]✓ Thắng +{profit:.4f}[/bold green]"
                        else:
                            data_socket["so_ki_thua"] += 1
                            data_socket["streak"] = 0
                            data_socket["lose_streak"] += 1
                            data_socket["max_lose_streak"] = max(
                                data_socket["max_lose_streak"],
                                data_socket["lose_streak"],
                            )
                            text = f"[bold red]✗ Thua -{data['bet_amount']:.4f}[/bold red]"
                        add_log(text)
                        ai_stats = ai_predictor.get_stats()
                        add_log(
                            f"Tỉ lệ thắng: {ai_stats['win_rate']:.1f}% ({ai_stats['learned_patterns']} ván)"
                        )
        except Exception as e:
            add_log(f"[bold red]❌ Lỗi kết nối:[/bold red] {e}")
            with lock:
                data_socket["out_socket"] = True
                data_socket["my_bet_amount"] = -1
            time.sleep(1)
def make_contact_panel():
    table = Table(expand=True, show_header=False, padding=(0, 1))
    table.add_column('Kênh', style='bold yellow', width=12)
    table.add_column('Liên kết', style='white')
    for name, link in contacts:
        table.add_row(name, link)
    return Panel(table, title='ADMIN CONTACTS', title_align='center', border_style='cyan', box=ROUNDED, padding=(0, 0))
def make_overview_stat_panel():
    with lock:
        win = stats.get('so_ki_win', 0)
        lose = stats.get('so_ki_thua', 0)
        total_games = win + lose
        tong_loi = stats.get('tong_loi', 0)
        current_streak = stats.get('streak', 0)
        max_streak = stats.get('max_streak', 0)
        max_lose_streak = stats.get('max_lose_streak', 0)
        lose_streak = stats.get('lose_streak', 0)
        loi_color = 'bold green' if tong_loi >= 0 else 'bold red'
        table = Table(expand=True, show_header=False, padding=(0, 1))
        table.add_column('Chỉ số', style='bold white', width=18)
        table.add_column('Giá trị', style='yellow')
        table.add_row('Tổng số trận', str(total_games))
        table.add_row('Số trận thắng', str(win), style='green')
        table.add_row('Chuỗi thắng', f'[bold cyan]{current_streak}[/bold cyan] (Max: {max_streak})')
        table.add_row('Số trận thua', str(lose), style='red')
        table.add_row('Chuỗi thua', f'[bold red]{lose_streak}[/bold red] (Max: {max_lose_streak})', style='red')
        table.add_row('Tổng lời/lỗ', f"[{loi_color}]{stats['tong_loi']:.4f}[/{loi_color}]")
        ai_stats = ai_predictor.get_stats()
        tlt = 0 if total_games == 0 else win / total_games * 100
        table.add_row('Tỉ lệ thắng', f'[bold magenta]{tlt:.1f}%[/bold magenta]')
    return Panel(table, title='THỐNG KÊ TỔNG QUAN', title_align='center', border_style='yellow', box=ROUNDED, padding=(0, 0))
def make_status_panel():
    with lock:
        my_room = data_socket.get('my_room', 0)
        room_name = room_names.get(my_room, f'Phòng {my_room}') if my_room else 'Chưa vào phòng'
        socket_disconnected = data_socket.get('out_socket', True)
        status_text = '[bold green]ĐANG CHẠY   [/bold green]' if socket_disconnected == False else '[bold red]MẤT KẾT NỐI  [/bold red]'
        table = Table(expand=True, show_header=False, padding=(0, 1))
        table.add_column('Thông tin', style='bold yellow', width=18)
        table.add_column('Giá trị', style='white')
        table.add_row('Trạng thái', status_text)
        table.add_row('Loại tiền', str(data_socket.get('asset_type', 'N/A')))
        table.add_row('Kì', f"[bold blue]{data_socket.get('issue_id', 0)}[/bold blue]")
        table.add_row('Phòng đang ở', f'[bold magenta]{room_name}[/bold magenta] ({my_room})')
        table.add_row('Số cược', f"[bold yellow]{data_socket.get('my_bet_amount', 0)}[/bold yellow]")
        countdown = data_socket.get('count_down', 9999)
        countdown_color = 'red' if countdown < 10 else 'green'
        table.add_row('Đếm ngược', f'[{countdown_color}]{countdown}s[/{countdown_color}]')
        str_asset = ''
        for i in asset:
            str_asset += f'{i} : {asset.get(i, 0):.4f} '
        table.add_row('Số dư', f'[bold yellow]{str_asset}[/bold yellow]')
    return Panel(table, title='TRẠNG THÁI HIỆN TẠI', title_align='center', border_style='green', box=ROUNDED, padding=(0, 0))
def make_rooms_table():
    table = Table(title=None, title_style='bold magenta', expand=True)
    table.add_column('ID', justify='center', width=5)
    table.add_column('Tên phòng', style='bold cyan')
    table.add_column('Số người', justify='center', width=10)
    table.add_column('Tổng cược', justify='right', width=15)
    with lock:
        rooms = data_socket.get('rooms', [])
        sorted_rooms = sorted(rooms, key=lambda room: room.get('room_id', 0), reverse=False)
        for room in sorted_rooms:
            rid = room.get('room_id', 0)
            name = room_names.get(rid, f'Phòng {rid}')
            users = room.get('user_cnt', 0)
            total_bet = room.get('total_bet_amount', 0)
            if rid == data_socket.get('my_room'):
                style = 'bold white on green'
            else:
                style = ''
            table.add_row(str(rid), name, str(users), f'[bold yellow]{total_bet:.4f}[/bold yellow]', style=style)
    return table
def make_log_panel():
    table = Table(expand=True, show_header=False, padding=(0, 1))
    table.add_column('Thời gian & Nội dung', style='white')
    with lock:
        if not logs:
            table.add_row('[italic gray]Đang chờ log hoạt động...[/italic gray]')
        else:
            for line in list(logs):
                table.add_row(line)
    return Panel(table, title='LOGS', title_align='center', border_style='yellow', box=ROUNDED, padding=(0, 0))
def lay_user_data():
    if os.path.exists('user_data.txt'):
        banner()
        x = input('Có muốn sử dụng lại dữ liệu cũ không (y/n): ')
        if x == 'y':
            with open('user_data.txt', 'r', encoding='utf-8') as f:
                return json.load(f)
    banner()               
    prints(247, 255, 97, '═══════════════════════════════════════════════')
    str_guide = '\nHướng dẫn lấy link:\n    0. Mở chrome\n    1. Truy cập website xworld.io\n    2. Đăng nhập vào tài khoản\n    3. Tìm và nhấp vào Vua thoát hiểm\n    4. Nhấn lập tức truy cập\n    5. Sao chép link website và dán vào đây\n'
    prints(218, 255, 125, str_guide)
    prints(247, 255, 97, '═══════════════════════════════════════════════')
    prints(125, 255, 168, '📋Nhập liên kết của bạn:', end=' ')
    link = input()
    user_id = link.split('&')[0].split('?userId=')[1]
    user_secretkey = link.split('&')[1].split('secretKey=')[1]
    prints(255, 255, 0, '\n 1. BUILD\n 2. USDT\n 3. WORLD\n')
    Coin = input('Nhập: ')
    if Coin == '1':
        Coin = 'BUILD'
    else:
        if Coin == '2':
            Coin = 'USDT'
        else:
            if Coin == '3':
                Coin = 'WORLD'
    bet_amount0 = float(input(f"{Fore.LIGHTCYAN_EX + f'Nhập số {Coin} đặt cho mỗi ván: '}"))
    prints(255, 255, 0, ' sau khi thua, số cược của ván sau sẽ bằng số cược của ván trước đó nhân với hệ số')
    heso = float(input(Fore.LIGHTCYAN_EX + 'Nhập hệ số: '))
    delay1 = int(input(Fore.LIGHTCYAN_EX + 'Sau bao nhiêu ván thì tạm nghỉ: '))
    delay2 = int(input(Fore.LIGHTCYAN_EX + f'Sau {delay1} ván thì tạm nghỉ bao nhiêu ván: '))
    user_data = {'user_id': int(user_id), 'user_secret_key': user_secretkey, 'Coin': Coin, 'bet_amount0': bet_amount0, 'heso': float(heso), 'delay1': delay1, 'delay2': delay2}
    with open('user_data.txt', 'w+', encoding='utf-8') as f:
        json.dump(user_data, f, indent=4, ensure_ascii=False)
    prints(5, 255, 0, 'Dữ liệu đã được lưu vào file user_data.txt')
    return user_data
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import os
import requests
import re
import hashlib
import subprocess
import platform
import time
import base64
import json
from colorama import init, Fore
import sys
init()
def stop_all_threads(threads: list):
    stop_event.set()
    for t in threads:
        if t.is_alive():
            t.join(timeout=2)
stop_event = threading.Event()

import shutil

def print_dashboard():
    os.system("cls" if os.name == "nt" else "clear")

    width = shutil.get_terminal_size().columns - 1
    if width < 100:
        width = 100

    inner = width - 2

    def line(text=""):
        text = text[:inner]
        print("║" + text.ljust(inner) + "║")

    def separator(title):
        title = f" {title} "
        remain = inner - len(title)
        left = remain // 2
        right = remain - left
        print("╠" + "═"*left + title + "═"*right + "╣")

    def header(title):
        title = f" {title} "
        remain = inner - len(title)
        left = remain // 2
        right = remain - left
        print("╔" + "═"*left + title + "═"*right + "╗")

    def footer():
        print("╚" + "═"*inner + "╝")

    win = stats.get("so_ki_win", 0)
    lose = stats.get("so_ki_thua", 0)
    total = win + lose
    tong_loi = stats.get("tong_loi", 0)
    streak = stats.get("streak", 0)
    max_streak = stats.get("max_streak", 0)
    lose_streak = stats.get("lose_streak", 0)
    max_lose_streak = stats.get("max_lose_streak", 0)

    issue = data_socket.get("issue_id", 0)
    countdown = data_socket.get("count_down", 0)
    my_room = data_socket.get("my_room", 0)
    bet_amount = data_socket.get("my_bet_amount", 0)
    coin = data_socket.get("asset_type", "BUILD")

    status = "● ĐANG CHẠY" if not data_socket.get("out_socket", True) else "● MẤT KẾT NỐI"
    balance_str = f"USDT {asset.get('USDT',0)} | WORLD {asset.get('WORLD',0)} | BUILD {asset.get('BUILD',0)}"
    winrate = 0 if total == 0 else round(win/total*100,1)

    header("🚀 BUILD DASHBOARD 🚀")

    line("Admin   : Lê Tuấn")
    line("Box Zalo: https://zalo.me/g/buxmoo796")
    line("Website : https://betammo.site")

    separator("📊 TRẠNG THÁI HỆ THỐNG")
    line(f"Trạng thái : {status} | Phòng : #{my_room}")
    line(f"Kì : {issue} | Đếm ngược : {countdown}s")
    line(f"Loại tiền : {coin} | Số cược : {bet_amount}")
    line(f"Số dư : {balance_str}")

    separator("📈 THỐNG KÊ")
    line(f"Tổng trận : {total} | Thắng : {win} | Thua : {lose}")
    line(f"Chuỗi thắng : {streak} (Max {max_streak}) | Chuỗi thua : {lose_streak} (Max {max_lose_streak})")
    line(f"Tổng lời/lỗ : {tong_loi:.4f} | Tỉ lệ thắng : {winrate}%")

    separator("🏠 DANH SÁCH PHÒNG")
    line("ID | Người | Tổng cược")

    for room in sorted(data_socket.get("rooms", []), key=lambda x: x.get("room_id",0)):
        rid = room.get("room_id",0)
        users = room.get("user_cnt",0)
        total_bet = room.get("total_bet_amount",0)
        line(f"{rid} | {users} | {total_bet:.4f}")

    separator("📜 LOGS GẦN NHẤT")
    for l in list(logs)[:5]:
        line(l)

    footer()

if __name__ == '__main__':
    try:
        user_data = lay_user_data()
    except Exception as e:
        print(f'{Fore.RED}Lỗi khi lấy dữ liệu người dùng: {e}')
        sys.exit(1)
    threads = []
    t1 = threading.Thread(target=connect_socket, args=(user_data.get('user_id', 0), user_data.get('user_secret_key', ''), user_data.get('Coin', 'BUILD')), name='WebSocket-Thread')
    t1.daemon = True
    t1.start()
    threads.append(t1)
    t2 = threading.Thread(target=check_and_bet, name='Betting-Thread')
    t2.daemon = True
    t2.start()
    threads.append(t2)
    t3 = threading.Thread(target=update_stats, name='Stats-Thread')
    t3.daemon = True
    t3.start()
    threads.append(t3)
    try:
        while True:
             print_dashboard()
             time.sleep(1)
    except KeyboardInterrupt:
        print(f'\n{Fore.YELLOW}Đã nhận Ctrl+C. Đang dừng tool...')
        stop_all_threads(threads)
        print(f'{Fore.LIGHTGREEN_EX}Tool đã dừng an toàn.')
        sys.exit(0)
    except Exception as e:
        print(f'{Fore.RED}Lỗi không mong muốn: {e}')
        stop_all_threads(threads)
        sys.exit(1)
