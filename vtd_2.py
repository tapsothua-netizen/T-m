global http
import random
import re
import ipaddress
import requests
import sys
import os
import time
import threading
import hashlib
import hmac
import secrets
import json
import base64
import traceback
import io
import inspect
from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl
from typing import Optional, Dict, Any, Tuple
from colorama import init, Fore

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

init(autoreset=True)
def prints(r, g, b, text='text', end='\n'):
    print(f'[38;2;{r};{g};{b}m{text}[0m', end=end)
NV = {1: 'Bậc thầy tấn công', 2: 'Quyền sắt', 3: 'Thợ lặn sâu', 4: 'Cơn lốc sân cỏ', 5: 'Hiếp sĩ phi nhanh', 6: 'Vua home run'}
class DependencyManager:
    REQUIRED = {'pycurl': 'pycurl', 'certifi': 'certifi', 'Crypto': 'cryptography'}
    @staticmethod
    def check_and_install():
        import subprocess
        import importlib
        import sys
        try:
            for module_name, package_name in DependencyManager.REQUIRED.items():
                try:
                    importlib.import_module(module_name)
                except ImportError:
                    print(f"[*] Installing {package_name}...")
                    try:
                        subprocess.check_call(
                            [
                                sys.executable,
                                "-m",
                                "pip",
                                "install",
                                package_name,
                            ],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL
                        )
                    except Exception as e:
                        print(f"[!] Failed to install {package_name}: {e}")
                        return False
            return True
        except ImportError:
            raise
class CryptoEngine:
    def __init__(self, key: Optional[bytes]=None):
        self._key = key or secrets.token_bytes(32)
        self._nonce_cache = set()
        self._nonce_max = 10000
    def get_key(self) -> bytes:
        return self._key
    def generate_signature(self, *components) -> Dict[str, Any]:
        timestamp = int(time.time() * 1000)
        nonce = secrets.token_hex(16)
        if len(self._nonce_cache) > self._nonce_max:
            self._nonce_cache.clear()
        message = '|'.join((str(c) for c in components)) + f'|{timestamp}|{nonce}'
        signature = hmac.new(self._key, message.encode('utf-8'), hashlib.sha256).hexdigest()
        return {'signature': signature, 'timestamp': timestamp, 'nonce': nonce}
    def verify_signature(self, signature: str, timestamp: int, nonce: str, *components, max_age: int=300000) -> Tuple[bool, str]:
        if abs(int(time.time() * 1000) - timestamp) > max_age:
            return (False, 'Timestamp expired')
        else:
            if nonce in self._nonce_cache:
                return (False, 'Nonce replayed')
            else:
                message = '|'.join((str(c) for c in components)) + f'|{timestamp}|{nonce}'
                expected = hmac.new(self._key, message.encode('utf-8'), hashlib.sha256).hexdigest()
                if not hmac.compare_digest(signature, expected):
                    return (False, 'Signature mismatch')
                else:
                    self._nonce_cache.add(nonce)
                    return (True, 'OK')
    @staticmethod
    def compute_hash(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()
class SecurityMonitor:
    def __init__(self):
        self._suspicious_patterns = ['hook', 'inject', 'monkey', 'patch', 'frida', 'mitmproxy', 'burp', 'intercept', 'proxy', 'debug', 'trace', 'mitm', 'charles', 'fiddler']
        self._baseline_modules = set(sys.modules.keys())
        self._check_count = 0
    def check_environment(self) -> Tuple[bool, str]:
        if sys.gettrace() is not None:
            return (False, 'Debugger detected')
        else:
            suspicious_vars = ['PYCHARM_HOSTED', 'VSCODE_CWD', 'DEBUGPY_PROCESS_ID', 'PYTHONBREAKPOINT', 'PYTHONINSPECT']
            for var in suspicious_vars:
                if os.environ.get(var):
                    return (False, f'Suspicious env: {var}')
            self._check_count += 1
            if self._check_count % 10 == 0:
                current_modules = set(sys.modules.keys())
                new_modules = current_modules - self._baseline_modules
                for mod_name in new_modules:
                    for pattern in self._suspicious_patterns:
                        if pattern in mod_name.lower():
                            return (False, f'Suspicious module: {mod_name}')
            return (True, 'OK')
    def check_caller_stack(self, max_depth=10):
        import inspect
        frame = None
        try:
            frame = inspect.currentframe()
            for _ in range(3):
                if not frame:
                    continue
                frame = frame.f_back
            depth = 0
            while frame and depth < max_depth:
                frame_info = inspect.getframeinfo(frame)
                filename = frame_info.filename.lower()
                func_name = frame.f_code.co_name.lower()
                for pattern in self._suspicious_patterns:
                    if pattern in filename or pattern in func_name:
                        del frame
                        return (False, f"Suspicious caller: {pattern}")
                frame = frame.f_back
                depth += 1
            del frame
            return (True, "OK")
        except Exception as e:
            del frame
            return (False, f"Stack check error: {e}")
class SecureRequestEngine:
    def __init__(self):
        self._crypto = CryptoEngine()
        self._monitor = SecurityMonitor()
        self._lock = threading.Lock()
        self._initialized = False
    def initialize(self):
        with self._lock:
            try:
                if self._initialized:
                    return True
                import pycurl
                import certifi
                self.pycurl = pycurl
                self.certifi = certifi
                self._initialized = True
                return True
            except Exception as e:
                print(f"[!] PyCURL init failed: {e}")
                return False
    def execute_request(self, config):
        ok, reason = self._monitor.check_environment()
        if not ok:
            self._emergency_shutdown(f"Environment check failed: {reason}")
        ok, reason = self._monitor.check_caller_stack()
        if not ok:
            self._emergency_shutdown(f"Caller check failed: {reason}")
        if not self._initialized:
            if not self.initialize():
                return {"error": "Failed to initialize PyCURL"}
        url = config.get("url", "")
        method = config.get("method", "GET").upper()
        headers = config.get("headers") or {}
        cookies = config.get("cookies")
        params = config.get("params")
        data = config.get("data")
        json_body = config.get("json")
        proxy = config.get("proxy")
        timeout = config.get("timeout", 15)
        verify = config.get("verify", True)
        from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
        import io
        import json
        import traceback
        if params:
            parsed = urlparse(url)
            query = dict(parse_qsl(parsed.query))
            query.update(params)
            url = urlunparse((
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                urlencode(query, doseq=True),
                parsed.fragment
            ))
        body_bytes = None
        if json_body is not None:
            body_bytes = json.dumps(json_body).encode("utf-8")
        elif data:
            if isinstance(data, dict):
                body_bytes = urlencode(data, doseq=True).encode("utf-8")
            elif isinstance(data, str):
                body_bytes = data.encode("utf-8")
            elif isinstance(data, (bytes, bytearray)):
                body_bytes = bytes(data)
        header_list = []
        for k, v in headers.items():
            header_list.append(f"{k}: {v}")
        if cookies:
            if isinstance(cookies, dict):
                cookie_str = "; ".join(f"{k}={v}" for k, v in cookies.items())
            else:
                cookie_str = str(cookies)
            header_list.append(f"Cookie: {cookie_str}")
        if body_bytes and not any(h.lower().startswith("content-type") for h in header_list):
            if json_body is not None:
                header_list.append("Content-Type: application/json")
            elif isinstance(data, dict):
                header_list.append("Content-Type: application/x-www-form-urlencoded")
        buf = io.BytesIO()
        header_buf = io.BytesIO()
        c = self.pycurl.Curl()
        try:
            c.setopt(self.pycurl.URL, url)
            c.setopt(self.pycurl.WRITEFUNCTION, buf.write)
            c.setopt(self.pycurl.HEADERFUNCTION, header_buf.write)
            c.setopt(self.pycurl.TIMEOUT, int(timeout))
            c.setopt(self.pycurl.CONNECTTIMEOUT, int(timeout) // 2)
            c.setopt(self.pycurl.FOLLOWLOCATION, 1)
            c.setopt(self.pycurl.MAXREDIRS, 5)
            c.setopt(self.pycurl.NOSIGNAL, 1)
            if verify:
                c.setopt(self.pycurl.CAINFO, self.certifi.where())
            else:
                c.setopt(self.pycurl.SSL_VERIFYPEER, 0)
                c.setopt(self.pycurl.SSL_VERIFYHOST, 0)
            if proxy:
                c.setopt(self.pycurl.PROXY, proxy)
            if method == "GET":
                c.setopt(self.pycurl.HTTPGET, 1)
            elif method == "POST":
                c.setopt(self.pycurl.POST, 1)
                if body_bytes:
                    c.setopt(self.pycurl.POSTFIELDS, body_bytes)
            else:
                c.setopt(self.pycurl.CUSTOMREQUEST, method)
                if body_bytes:
                    c.setopt(self.pycurl.POSTFIELDS, body_bytes)
            if header_list:
                c.setopt(self.pycurl.HTTPHEADER, header_list)
            if not any(h.lower().startswith("user-agent") for h in header_list):
                c.setopt(self.pycurl.USERAGENT, "Mozilla/5.0 (SecureEngine/4.0)")
            c.perform()
            status = c.getinfo(self.pycurl.RESPONSE_CODE)
            body = buf.getvalue()
            headers_raw = header_buf.getvalue()
            return {
                "status": status,
                "body": body,
                "headers": headers_raw.decode("utf-8", errors="ignore"),
                "url": c.getinfo(self.pycurl.EFFECTIVE_URL),
                "error": None,
            }
        except Exception as e:
            return {
                "status": 0,
                "body": b"",
                "headers": "",
                "url": url,
                "error": str(e),
                "traceback": traceback.format_exc(),
            }
        finally:
            c.close()
            buf.close()
            header_buf.close()
    def _emergency_shutdown(self, reason: str):
        print(f'\n[!!!] SECURITY BREACH: {reason}', file=sys.stderr)
        os._exit(1)
class SecureSession:
    def __init__(self, engine, proxy=None, headers=None, cookiefile=None):
        self.engine = engine
        self.proxy = proxy
        self.headers = headers or {}
        self.cookiefile = cookiefile
    def request(self, method, url, **kwargs):
        if self.proxy and 'proxy' not in kwargs:
                kwargs['proxy'] = self.proxy
        if self.headers:
            h = kwargs.get('headers', {})
            h.update(self.headers)
            kwargs['headers'] = h
        return self.engine.execute_request(method, url, **kwargs)
    def get(self, url, **kwargs):
        return self.request('GET', url, **kwargs)
    def post(self, url, **kwargs):
        return self.request('POST', url, **kwargs)
class SecureHTTP:
    # ***<module>.SecureHTTP: Failure: Different bytecode
    _instance = None
    _lock = threading.Lock()
    def __new__(cls):
        # ***<module>.SecureHTTP.__new__: Failure: Different control flow
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._engine = SecureRequestEngine()
            return cls._instance
    def request(self, url: str, method: str='GET', **kwargs) -> Dict[str, Any]:
        config = {'url': url, 'method': method, **kwargs}
        return self._engine.execute_request(config)
    def get(self, url: str, **kwargs) -> Dict[str, Any]:
        return self.request(url, 'GET', **kwargs)
    def post(self, url: str, **kwargs) -> Dict[str, Any]:
        return self.request(url, 'POST', **kwargs)
    def put(self, url: str, **kwargs) -> Dict[str, Any]:
        return self.request(url, 'PUT', **kwargs)
    def delete(self, url: str, **kwargs) -> Dict[str, Any]:
        return self.request(url, 'DELETE', **kwargs)
    def create_session(self, proxy=None, headers=None, cookiefile=None):
        return SecureSession(self.engine, proxy=proxy, headers=headers, cookiefile=cookiefile)
def decode_response(response: Dict[str, Any], encoding: str='utf-8') -> str:
    if response.get('error'):
        return ''
    else:
        body = response.get('body', b'')
        if isinstance(body, bytes):
            return body.decode(encoding, errors='ignore')
        else:
            return str(body)
def parse_json_response(response: Dict[str, Any]) -> Any:
    if response.get('error'):
        return
    else:
        try:
            text = decode_response(response)
            return json.loads(text)
        except:
            return None
if not DependencyManager.check_and_install():
    print('[!] Failed to install dependencies', file=sys.stderr)
    sys.exit(1)
http = SecureHTTP()
import sys
import os
import time
import threading
import hashlib
import hmac
import secrets
import json
import base64
import traceback
import io
import inspect
from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl
from typing import Optional, Dict, Any, Tuple
class DependencyManager:
    """Quản lý cài đặt thư viện tự động"""
    REQUIRED = {'pycurl': 'pycurl', 'certifi': 'certifi'}
    @staticmethod
    def check_and_install():
        import subprocess
        import importlib
        import sys
        for module_name, package_name in DependencyManager.REQUIRED.items():
            try:
                importlib.import_module(module_name)
            except ImportError:
                print(f"[*] Installing {package_name}...")
                try:
                    subprocess.check_call(
                        [
                            sys.executable,
                            "-m",
                            "pip",
                            "install",
                            package_name,
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except Exception as e:
                    print(f"[!] Failed to install {package_name}: {e}")
                    return False
        return True
class CryptoEngine:
    def __init__(self, key: Optional[bytes]=None):
        self._key = key or secrets.token_bytes(32)
        self._nonce_cache = set()
        self._nonce_max = 10000
    def get_key(self) -> bytes:
        return self._key
    def generate_signature(self, *components) -> Dict[str, Any]:
        """Tạo chữ ký HMAC với timestamp và nonce"""
        timestamp = int(time.time() * 1000)
        nonce = secrets.token_hex(16)
        if len(self._nonce_cache) > self._nonce_max:
            self._nonce_cache.clear()
        message = '|'.join((str(c) for c in components)) + f'|{timestamp}|{nonce}'
        signature = hmac.new(self._key, message.encode('utf-8'), hashlib.sha256).hexdigest()
        return {'signature': signature, 'timestamp': timestamp, 'nonce': nonce}
    def verify_signature(self, signature: str, timestamp: int, nonce: str, *components, max_age: int=300000) -> Tuple[bool, str]:
        """Xác thực chữ ký"""
        if abs(int(time.time() * 1000) - timestamp) > max_age:
            return (False, 'Timestamp expired')
        else:
            if nonce in self._nonce_cache:
                return (False, 'Nonce replayed')
            else:
                message = '|'.join((str(c) for c in components)) + f'|{timestamp}|{nonce}'
                expected = hmac.new(self._key, message.encode('utf-8'), hashlib.sha256).hexdigest()
                if not hmac.compare_digest(signature, expected):
                    return (False, 'Signature mismatch')
                else:
                    self._nonce_cache.add(nonce)
                    return (True, 'OK')
    @staticmethod
    def compute_hash(data: bytes) -> str:
        """Tính hash SHA-256 của data"""
        return hashlib.sha256(data).hexdigest()
class SecurityMonitor:
    """Monitor bảo mật tổng hợp"""
    def __init__(self):
        self._suspicious_patterns = ['hook', 'inject', 'monkey', 'patch', 'frida', 'mitmproxy', 'burp', 'intercept', 'proxy', 'debug', 'trace', 'mitm', 'charles', 'fiddler']
        self._baseline_modules = set(sys.modules.keys())
        self._check_count = 0
    def check_environment(self) -> Tuple[bool, str]:
        """Kiểm tra môi trường runtime"""
        if sys.gettrace() is not None:
            return (False, 'Debugger detected')
        else:
            suspicious_vars = ['PYCHARM_HOSTED', 'VSCODE_CWD', 'DEBUGPY_PROCESS_ID', 'PYTHONBREAKPOINT', 'PYTHONINSPECT']
            for var in suspicious_vars:
                if os.environ.get(var):
                    return (False, f'Suspicious env: {var}')
            self._check_count += 1
            if self._check_count % 10 == 0:
                current_modules = set(sys.modules.keys())
                new_modules = current_modules - self._baseline_modules
                for mod_name in new_modules:
                    for pattern in self._suspicious_patterns:
                        if pattern in mod_name.lower():
                            return (False, f'Suspicious module: {mod_name}')
            return (True, 'OK')
    def check_caller_stack(self, max_depth=10):
        import inspect
        frame = inspect.currentframe()
        try:
            for _ in range(3):
                if not frame:
                    break
                frame = frame.f_back
            depth = 0
            while frame and depth < max_depth:
                frame_info = inspect.getframeinfo(frame)
                filename = frame_info.filename.lower()
                func_name = frame.f_code.co_name.lower()
                for pattern in self._suspicious_patterns:
                    if pattern in filename or pattern in func_name:
                        return (
                            False,
                            f"Suspicious caller: {pattern}",
                        )
                frame = frame.f_back
                depth += 1
            return (True, "OK")
        except Exception as e:
            return (False, f"Stack check error: {e}")
        finally:
            try:
                del frame
            except Exception:
                pass
class SecureRequestEngine:
    """Engine thực hiện request với pycurl"""
    def __init__(self):
        self._crypto = CryptoEngine()
        self._monitor = SecurityMonitor()
        self._lock = threading.Lock()
        self._initialized = False
    def initialize(self):
        with self._lock:
            try:
                if self._initialized:
                    return True
                import pycurl
                import certifi
                self.pycurl = pycurl
                self.certifi = certifi
                self._initialized = True
                return True
            except Exception as e:
                print(f"[!] PyCURL init failed: {e}")
                return False
    def execute_request(self, config):
        import io
        import json
        import traceback
        from urllib.parse import (
            urlparse,
            parse_qsl,
            urlencode,
            urlunparse,
        )
        ok, reason = self._monitor.check_environment()
        if not ok:
            self._emergency_shutdown(f"Environment check failed: {reason}")
        ok, reason = self._monitor.check_caller_stack()
        if not ok:
            self._emergency_shutdown(f"Caller check failed: {reason}")
        if not self._initialized:
            if not self.initialize():
                return {"error": "Failed to initialize PyCURL"}
        url = config.get("url", "")
        method = config.get("method", "GET").upper()
        headers = config.get("headers") or {}
        cookies = config.get("cookies")
        params = config.get("params")
        data = config.get("data")
        json_body = config.get("json")
        proxy = config.get("proxy")
        timeout = config.get("timeout", 15)
        verify = config.get("verify", True)
        if params:
            parsed = urlparse(url)
            query = dict(parse_qsl(parsed.query))
            query.update(params)
            url = urlunparse(
                (
                    parsed.scheme,
                    parsed.netloc,
                    parsed.path,
                    parsed.params,
                    urlencode(query, doseq=True),
                    parsed.fragment,
                )
            )
        body_bytes = None
        if json_body is not None:
            body_bytes = json.dumps(json_body).encode("utf-8")
        elif data:
            if isinstance(data, dict):
                body_bytes = urlencode(data, doseq=True).encode("utf-8")
            elif isinstance(data, str):
                body_bytes = data.encode("utf-8")
            elif isinstance(data, (bytes, bytearray)):
                body_bytes = bytes(data)
        header_list = []
        for k, v in headers.items():
            header_list.append(f"{k}: {v}")
        if cookies:
            if isinstance(cookies, dict):
                cookie_str = "; ".join(f"{k}={v}" for k, v in cookies.items())
            else:
                cookie_str = str(cookies)
            header_list.append(f"Cookie: {cookie_str}")
        if body_bytes and not any(
            h.lower().startswith("content-type:") for h in header_list
        ):
            if json_body is not None:
                header_list.append("Content-Type: application/json")
            elif isinstance(data, dict):
                header_list.append(
                    "Content-Type: application/x-www-form-urlencoded"
                )
        buf = io.BytesIO()
        header_buf = io.BytesIO()
        c = self.pycurl.Curl()
        try:
            c.setopt(self.pycurl.URL, url)
            c.setopt(self.pycurl.WRITEFUNCTION, buf.write)
            c.setopt(self.pycurl.HEADERFUNCTION, header_buf.write)
            c.setopt(self.pycurl.TIMEOUT, int(timeout))
            c.setopt(self.pycurl.CONNECTTIMEOUT, int(timeout) // 2)
            c.setopt(self.pycurl.FOLLOWLOCATION, 1)
            c.setopt(self.pycurl.MAXREDIRS, 5)
            c.setopt(self.pycurl.NOSIGNAL, 1)
            if verify:
                c.setopt(self.pycurl.CAINFO, self.certifi.where())
            else:
                c.setopt(self.pycurl.SSL_VERIFYPEER, 0)
                c.setopt(self.pycurl.SSL_VERIFYHOST, 0)
            if proxy:
                c.setopt(self.pycurl.PROXY, proxy)
            if method == "GET":
                c.setopt(self.pycurl.HTTPGET, 1)
            elif method == "POST":
                c.setopt(self.pycurl.POST, 1)
                if body_bytes:
                    c.setopt(self.pycurl.POSTFIELDS, body_bytes)
            else:
                c.setopt(self.pycurl.CUSTOMREQUEST, method)
                if body_bytes:
                    c.setopt(self.pycurl.POSTFIELDS, body_bytes)
            if header_list:
                c.setopt(self.pycurl.HTTPHEADER, header_list)
            if not any(
                h.lower().startswith("user-agent:") for h in header_list
            ):
                c.setopt(
                    self.pycurl.USERAGENT,
                    "Mozilla/5.0 (SecureEngine/4.0)",
                )
            c.perform()
            status = c.getinfo(self.pycurl.RESPONSE_CODE)
            body = buf.getvalue()
            headers_raw = header_buf.getvalue()
            return {
                "status": status,
                "body": body,
                "headers": headers_raw.decode("utf-8", errors="ignore"),
                "url": c.getinfo(self.pycurl.EFFECTIVE_URL),
                "error": None,
            }
        except Exception as e:
            return {
                "status": 0,
                "body": b"",
                "headers": "",
                "url": url,
                "error": str(e),
                "traceback": traceback.format_exc(),
            }
        finally:
            try:
                c.close()
            except Exception:
                pass
            try:
                buf.close()
            except Exception:
                pass
            try:
                header_buf.close()
            except Exception:
                pass
    def _emergency_shutdown(self, reason: str):
        """Tắt khẩn cấp khi phát hiện tấn công"""
        print(f'\n[!!!] SECURITY BREACH: {reason}', file=sys.stderr)
        os._exit(1)
class SecureHTTP:
    # ***<module>.SecureHTTP: Failure: Different bytecode
    """API công khai cho secure HTTP requests"""
    _instance = None
    _lock = threading.Lock()
    def __new__(cls):
        # ***<module>.SecureHTTP.__new__: Failure: Different control flow
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._engine = SecureRequestEngine()
            return cls._instance
    def request(self, url: str, method: str='GET', **kwargs) -> Dict[str, Any]:
        """\n        Thực hiện HTTP request\n        \n        Args:\n            url: URL đích\n            method: HTTP method (GET, POST, PUT, DELETE, etc.)\n            headers: Dict headers\n            cookies: Dict hoặc string cookies\n            params: Dict query parameters\n            data: Dict, str, hoặc bytes cho request body\n            json: Dict cho JSON body (tự động set Content-Type)\n            proxy: Proxy string (http://host:port)\n            timeout: Timeout in seconds\n            verify: Verify SSL (default True)\n        \n        Returns:\n            Dict with keys: status, body, headers, url, error\n        """
        config = {'url': url, 'method': method, **kwargs}
        return self._engine.execute_request(config)
    def get(self, url: str, **kwargs) -> Dict[str, Any]:
        """HTTP GET request"""
        return self.request(url, 'GET', **kwargs)
    def post(self, url: str, **kwargs) -> Dict[str, Any]:
        """HTTP POST request"""
        return self.request(url, 'POST', **kwargs)
    def put(self, url: str, **kwargs) -> Dict[str, Any]:
        """HTTP PUT request"""
        return self.request(url, 'PUT', **kwargs)
    def delete(self, url: str, **kwargs) -> Dict[str, Any]:
        return self.request(url, 'DELETE', **kwargs)
def decode_response(response: Dict[str, Any], encoding: str='utf-8') -> str:
    if response.get('error'):
        return ''
    else:
        body = response.get('body', b'')
        if isinstance(body, bytes):
            return body.decode(encoding, errors='ignore')
        else:
            return str(body)
def parse_json_response(response: Dict[str, Any]) -> Any:
    """Parse JSON response"""
    if response.get('error'):
        return
    else:
        try:
            text = decode_response(response)
            return json.loads(text)
        except:
            return None
async def send_secure_request(url: str, method: str='GET', headers: Optional[Dict[str, str]]=None, cookies: Optional[Dict[str, str]]=None, params: Optional[Dict[str, Any]]=None, data: Optional[Any]=None, json: Optional[Dict[str, Any]]=None, proxy: Optional[str]=None, timeout: int=15, verify: bool=True) -> Dict[str, Any]:
    # ***<module>.send_secure_request: Failure: Different control flow
    if not url or not isinstance(url, str):
        return {'status': 0, 'body': b'', 'text': '', 'headers': '', 'url': url or '', 'error': 'Invalid URL', 'ok': False}
    else:
        config = {'url': url, 'method': method.upper() if method else 'GET', 'timeout': timeout if timeout and timeout > 0 else 15, 'verify': verify}
        if headers and isinstance(headers, dict):
                config['headers'] = headers
        if cookies and isinstance(cookies, dict):
                config['cookies'] = cookies
        if params and isinstance(params, dict):
                config['params'] = params
        if json is not None and isinstance(json, dict):
            config['json'] = json
        else:
            if data is not None:
                config['data'] = data
        if proxy and isinstance(proxy, str):
                config['proxy'] = proxy
        response = http.request(**config)
        result = {'status': response.get('status', 0), 'body': response.get('body', b''), 'text': '', 'headers': response.get('headers', ''), 'url': response.get('url', url), 'error': response.get('error'), 'ok': False}
        try:
            body_bytes = result['body']
            if isinstance(body_bytes, bytes):
                result['text'] = body_bytes.decode('utf-8', errors='ignore')
            else:
                result['text'] = str(body_bytes)
        except:
            result['text'] = ''
        result['ok'] = 200 <= result['status'] < 300 and result['error'] is None
        return result
if not DependencyManager.check_and_install():
    print('[!] Failed to install dependencies', file=sys.stderr)
    sys.exit(1)
http = SecureHTTP()
def format_proxy(raw: str, scheme: str='http') -> str:
    parts = raw.split(':')
    if len(parts) < 4:
        raise ValueError('Proxy không đúng định dạng ip:port:user:pass')
    else:
        ip = ':'.join(parts[:(-3)]) if len(parts) > 4 else parts[0]
        port = parts[(-3)]
        user = parts[(-2)]
        password = parts[(-1)]
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.version == 6:
                return f'{scheme}://{user}:{password}@[${ip}]:{port}'
            else:
                return f'{scheme}://{user}:{password}@{ip}:{port}'
        except ValueError:
            raise ValueError('Địa chỉ IP không hợp lệ')
def home(headers, Coin):
    params = {'asset': Coin}
    response = http.get('https://api.sprintrun.win/sprint/home', params=params, headers=headers)
    return response['body'].decode('utf-8')
def info(headers, ki, Coin):
    try:
        params = {
            "issue": str(ki),
            "asset": Coin,
        }
        response = json.loads(
            http.get(
                "https://api.sprintrun.win/sprint/issue_result",
                params=params,
                headers=headers,
            )["body"].decode("utf-8")
        )
        if len(response["data"]["athlete_rank"]) > 0:
            return response
        return None
    except Exception as e:
        print(e)
        return info(headers, ki, Coin)
def bet_cdtd(headers, ki, kq, Coin, bet_amount, type_bet):
    try:
        json_data = {
            "issue_id": int(ki),
            "bet_group": type_bet,
            "asset_type": Coin,
            "athlete_id": kq,
            "bet_amount": bet_amount,
        }
        response = json.loads(
            http.post(
                "https://api.sprintrun.win/sprint/bet",
                headers=headers,
                json=json_data,
            )["body"].decode("utf-8")
        )
        if response["code"] == 0 and response["msg"] == "ok":
            return None
        return None
    except Exception as e:
        prints(255, 0, 0, f"Lỗi khi đặt {Coin}: {e}")
        return None
def random_result(so_nguoi):
    li = [1, 2, 3, 4, 5, 6]
    kq = []
    for i in range(int(so_nguoi)):
        x = random.choice(li)
        kq.append(x)
        li.remove(x)
    return kq
def check_result(headers, Coin, bot_chon, type_game):
    res = json.loads(home(headers, Coin))
    ki = res['data']['issue_id']
    while True:
        if int(res['data']['expire_seconds']) <= 1:
            prints(255, 255, 0, 'Bắt đầu ván chơi...         ', end='\r')
            break
        else:
            res = json.loads(home(headers, Coin))
            if 'data' in res:
                prints(255, 255, 0, 'Ván chơi còn ' + str(res['data']['expire_seconds']) + ' giây sẽ bát đầu...', end='\r')
    time.sleep(8)
    re_end = info(headers, ki, Coin)
    prints(255, 255, 0, f"Kì {re_end['data']['issue_id']} - Người về nhất: {re_end['data']['athlete_rank'][0]} {NV[int(re_end['data']['athlete_rank'][0])]}")
    prints(5, 255, 0, f"Tổng đặt {re_end['data']['my_total_bet']:.10f} - tổng nhận: {(Fore.GREEN + str(re_end['data']['my_total_award']) if re_end['data']['my_total_award']!= 0 else Fore.RED + str(re_end['data']['my_total_award']))}")
    json_data = {'issue_id': re_end['data']['issue_id'], 'top1': re_end['data']['athlete_rank'][0], 'my_total_bet': re_end['data']['my_total_bet'], 'my_total_award': re_end['data']['my_total_award'], 'kq': re_end['data']['athlete_rank'][0] in bot_chon if type_game == 'winner' else re_end['data']['athlete_rank'][0] not in bot_chon, 'bot_chon': bot_chon}
    return json_data
def vanchoi(headers, Coin, history, he_so, bet_amount0, type_bet, So_nv):
    res = json.loads(home(headers, Coin))
    ki = res['data']['issue_id']
    bot_chon = random_result(int(So_nv))
    prints(0, 255, 234, 'Sẽ đặt vào ' + str(bot_chon) + f', Loại: {type_bet}')
    bet_amount = bet_amount0 / len(bot_chon)
    if len(history) > 0 and history[0]['kq'] == False:
            bet_amount = history[0]['my_total_bet'] * he_so / len(bot_chon)
    for i in bot_chon:
        bet_cdtd(headers, ki, i, Coin, bet_amount, type_bet)
    data = check_result(headers, Coin, bot_chon, type_bet)
    return data
def user_asset(headers):
    try:
        json_data = {'user_id': int(headers['user-id']), 'source': 'home'}
        response = json.loads(http.post('https://wallet.3games.io/api/wallet/user_asset', headers=headers, json=json_data)['body'].decode('utf-8'))
        asset = {'USDT': response['data']['user_asset']['USDT'], 'WORLD': response['data']['user_asset']['WORLD'], 'BUILD': response['data']['user_asset']['BUILD']}
        return asset
    except Exception as e:
        prints(255, 0, 0, f'Lỗi khi lấy số dư: {e}')
        return user_asset(headers)

def main():
    # ***<module>.main: Failure: Different control flow
    banner()
    try:
        with open('ctool-data-xw-cdtd.txt', 'r', encoding='utf-8') as f:
            re = json.loads(f.read())
        user_id, user_secretkey = (re['user-id'], re['user-secret-key'])
        with open('ctool-config-cdtd.txt', 'r', encoding='utf-8') as f:
            re = json.loads(f.read())
        Coin = re['Coin']
        he_so = re['he_so']
        bet_amount0 = re['bet_amount0']
        type_bet = re['type_bet']
        So_nv = re['So_nv']
    except Exception as e:
        prints(255, 0, 0, e)
        prints(255, 255, 0, 'Hãy cấu hình trước khi chạy tool')
    headers = {'accept': '*/*', 'accept-language': 'vi,en;q=0.9', 'content-type': 'application/json', 'origin': 'https://sprintrun.win', 'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Mobile Safari/537.36', 'user-id': str(user_id), 'user-login': 'login_v2', 'user-secret-key': user_secretkey}
    stats = {'win': 0, 'lose': 0, 'win_streak': 0, 'max_win_streak': 0, 'lose_streak': 0, 'max_lose_streak': 0, 'earn': 0}
    history = []
    res = json.loads(home(headers, Coin))
    while True:
        print('-----------------------------------------------')
        asset = user_asset(headers)
        prints(0, 255, 238, f"USDT: {asset['USDT']:.4f} | WORLD: {asset['WORLD']:.4f} | BUILD: {asset['BUILD']:.4f}")
        prints(5, 255, 0, f"Thắng: {stats['win']}/{stats['win'] + stats['lose']} ({(stats['win'] / (stats['win'] + stats['lose']) * 100 if stats['win'] + stats['lose'] > 0 else 0):.2f}%)")
        prints(5, 255, 0, f"Chuỗi thắng: {stats['win_streak']} (Max: {stats['max_win_streak']} )")
        prints(5, 255, 0, f"Chuỗi thua: {stats['lose_streak']} (Max: {stats['max_lose_streak']} )")
        if stats['earn'] < 0:
            prints(255, 0, 0, f"Lời: {stats['earn']:.10f}")
        else:
            prints(5, 255, 0, f"Lời: {stats['earn']:.10f}")
        res = vanchoi(headers, Coin, history, he_so, bet_amount0, type_bet, So_nv)
        history.insert(0, res)
        if res['kq']:
            stats['win'] += 1
            stats['win_streak'] += 1
            stats['max_win_streak'] = max(stats['win_streak'], stats['max_win_streak'])
            stats['lose_streak'] = 0
        else:
            stats['win_streak'] = 0
            stats['lose'] += 1
            stats['lose_streak'] += 1
            stats['max_lose_streak'] = max(stats['max_lose_streak'], stats['lose_streak'])
        stats['earn'] += (-1) * res['my_total_bet'] + res['my_total_award']
        
def input_float(msg, default):
    x = input(msg).strip()
    return float(x) if x else default
        
def cauhinh():
    if os.path.exists('ctool-data-xw-cdtd.txt'):
        prints(255, 255, 0, 'Bạn có muốn sửa dụng lại thông tin Xworld đã lưu không? (y/n): ', end='')
        x = input()
        if x == 'n':
            str = '\n    Huướng dẫn lấy link:\n    1.Truy cập vào trang web xworld.io\n    2.Đăng nhập tải khoản của bạn\n    3.Tìm và nhấn vào chạy đua tốc độ\n    4. Nhấn lập tức truy cập\n    5.Copy link trang web đó và dán vào đây\n'
            prints(218, 255, 125, str)
            prints(247, 255, 97, '═══════════════════════════════════════════════')
            prints(125, 255, 168, '📋Nhập link của bạn:', end=' ')
            link = input()
            user_id = link.split('&')[0].split('?userId=')[1]
            user_secretkey = link.split('&')[1].split('secretKey=')[1]
            prints(218, 255, 125, f'    User id của bạn là {user_id}')
            prints(218, 255, 125, f'    User secret key của bạn là {user_secretkey}')
            json_data = {'user-id': user_id, 'user-secret-key': user_secretkey}
            with open('ctool-data-xw-cdtd.txt', 'w+', encoding='utf-8') as f:
                json.dump(json_data, f, indent=4, ensure_ascii=False)
                prints(5, 255, 0, 'Đã lưu dữ liệu vào file ctool-data-xw-cdtd.txt')
    else:
        str = '\n    Huướng dẫn lấy link:\n    1.Truy cập vào trang web xworld.io\n    2.Đăng nhập tải khoản của bạn\n    3.Tìm và nhấn vào chạy đua tốc độ\n    4. Nhấn lập tức truy cập\n    5.Copy link trang web đó và dán vào đây\n'
        prints(218, 255, 125, str)
        prints(247, 255, 97, '═══════════════════════════════════════════════')
        prints(125, 255, 168, '📋Nhập link của bạn:', end=' ')
        link = input()
        user_id = link.split('&')[0].split('?userId=')[1]
        user_secretkey = link.split('&')[1].split('secretKey=')[1]
        prints(218, 255, 125, f'    User id của bạn là {user_id}')
        prints(218, 255, 125, f'    User secret key của bạn là {user_secretkey}')
        json_data = {'user-id': user_id, 'user-secret-key': user_secretkey}
        with open('ctool-data-xw-cdtd.txt', 'w+', encoding='utf-8') as f:
            json.dump(json_data, f, indent=4, ensure_ascii=False)
            prints(5, 255, 0, 'Đã lưu dữ liệu vào file ctool-data-xw-cdtd.txt')

    # ===== FIX LOOP =====
    if os.path.exists('ctool-config-cdtd.txt'):
        prints(255, 255, 0, 'Bạn có muốn sửa dụng lại cấu hình Xworld đã lưu không? (y/n): ', end='')
        x = input()
        if x == 'n':
            str = '\n    Nhập loại tiền mà bạn muốn chơi:\n        1.USDT\n        2.BUILD\n        3.WORLD\n'
            prints(219, 237, 138, str)
            while True:
                prints(125, 255, 168, 'Nhập loại tiền bạn muốn chơi (1/2/3):', end=' ')
                x = input()
                if x in ['1', '2', '3']:

                    if x == '1':
                        Coin = 'USDT'
                    elif x == '2':
                        Coin = 'BUILD'
                    else:
                        Coin = 'WORLD'

                    bet_amount0 = float(input(f'Nhập số {Coin} muốn đặt: '))
                    he_so = float(input('Nhập hệ số cược sau thua: '))

                    prints(255, 255, 0, '\n  1. Đặt vào "Ai là quán quân"\n  2. Đặt vào "Ai không là quán quân"\n')
                    type_bet = input('Chọn loại đặt:')
                    if type_bet == '1':
                        type_bet = 'winner'
                    else:
                        type_bet = 'not_winner'

                    So_nv = int(input(Fore.LIGHTWHITE_EX + 'Đặt vào bao nhiêu người: '))

                    json_config = {
                        'Coin': Coin,
                        'he_so': he_so,
                        'bet_amount0': bet_amount0,
                        'type_bet': type_bet,
                        'So_nv': So_nv
                    }

                    with open('ctool-config-cdtd.txt', 'w+', encoding='utf-8') as f:
                        json.dump(json_config, f, indent=4, ensure_ascii=False)
                        prints(5, 255, 0, 'Đã lưu dữ liệu vào file ctool-config-cdtd.txt')

                    break  # 🔥 FIX dừng loop
                else:
                    prints(247, 30, 30, 'Nhập sai, vui lòng nhập lại ...', end='\r')

    else:
        str = '\nNhập loại tiền mà bạn muốn chơi:\n    1.USDT\n    2.BUILD\n    3.WORLD\n'
        prints(219, 237, 138, str)
        while True:
            prints(125, 255, 168, 'Nhập loại tiền bạn muốn chơi (1/2/3):', end=' ')
            x = input()
            if x in ['1', '2', '3']:

                if x == '1':
                    Coin = 'USDT'
                elif x == '2':
                    Coin = 'BUILD'
                else:
                    Coin = 'WORLD'

                bet_amount0 = float(input(f'Nhập số {Coin} muốn đặt: '))
                he_so = float(input('Nhập hệ số cược sau thua: '))

                prints(255, 255, 0, '\n1. Đặt vào "Ai là quán quân"\n2. Đặt vào "Ai không là quán quân"\n')
                type_bet = input('Chọn loại đăt:')
                if type_bet == '1':
                    type_bet = 'winner'
                else:
                    type_bet = 'not_winner'

                So_nv = int(input(Fore.LIGHTWHITE_EX + 'Đặt vào bao nhiêu người: '))

                json_config = {
                    'Coin': Coin,
                    'he_so': he_so,
                    'bet_amount0': bet_amount0,
                    'type_bet': type_bet,
                    'So_nv': So_nv
                }

                with open('ctool-config-cdtd.txt', 'w+', encoding='utf-8') as f:
                    json.dump(json_config, f, indent=4, ensure_ascii=False)
                    prints(5, 255, 0, 'Đã lưu dữ liệu vào file ctool-config-cdtd.txt')

                break  # 🔥 FIX dừng loop
            else:
                prints(247, 30, 30, 'Nhập sai, vui lòng nhập lại ...', end='\r')
try:
    banner()
    while True:
        prints(255, 255, 0, "\n          1. Cấu hình \n          2. chạy tool\n        ")
        x = input(Fore.LIGHTWHITE_EX + "Nhập: ")
        if x == "1":
            cauhinh()
        elif x == "2":
            main()
except Exception as e:
    print(Fore.RED + f"Lỗi xảy ra trong quá trình chạy tool: {e}")
    e = None                