import tornado.ioloop
import tornado.web
import tornado.websocket
import redis
import json
import threading
import sys

# 添加日志到文件
LOG_FILE = 'G:/py_program/bishe/logs/tornado_debug.log'

def log(msg):
    print(msg)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"{msg}\n")
    except:
        pass

class WebSocketHandler(tornado.websocket.WebSocketHandler):
    def __init__(self, application, request, **kwargs):
        super().__init__(application, request, **kwargs)
        self.redis_host = '120.26.113.105'
        self.redis_port = 6379
        self.redis_db = 0
        self.task_id = None
        self.redis_thread = None
        self.running = False
        self.main_loop = tornado.ioloop.IOLoop.current()  # 保存主 IOLoop 引用

    def check_origin(self, origin):
        log(f"check_origin: origin={origin}")
        return True

    def open(self):
        log("WebSocket: 连接打开")

    def on_message(self, message):
        log(f"WebSocket: 收到消息: {message}")
        try:
            data = json.loads(message)
            action = data.get('action')
            task_id = data.get('task_id')

            if action == 'subscribe':
                self.task_id = task_id
                log(f"WebSocket: 订阅请求, task_id={task_id}")
                if self.task_id:
                    channel = f'capture:{self.task_id}'
                    log(f"WebSocket: 准备订阅频道: {channel}")
                    # 启动线程监听 Redis
                    self.running = True
                    self.redis_thread = threading.Thread(
                        target=self.listen_redis,
                        args=(channel,)
                    )
                    self.redis_thread.daemon = True
                    self.redis_thread.start()
                    log(f"WebSocket: Redis监听线程已启动")
            else:
                log(f"WebSocket: 未知动作: {action}")
        except Exception as e:
            log(f"WebSocket: 处理消息出错: {e}")

    def on_close(self):
        log(f"WebSocket: 连接关闭, task_id={self.task_id}")
        self.running = False
        if self.redis_thread:
            self.redis_thread.join(timeout=2)

    def listen_redis(self, channel):
        """在新线程中监听 Redis 消息"""
        log(f"Redis线程: 启动, channel={channel}")
        try:
            # 创建新的 Redis 连接用于订阅
            redis_client = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                db=self.redis_db,
                socket_timeout=None,
                socket_connect_timeout=5
            )
            pubsub = redis_client.pubsub()
            pubsub.subscribe(channel)
            log(f"Redis线程: 已订阅 {channel}")

            # 获取订阅确认
            msg = pubsub.get_message(timeout=5)
            log(f"Redis线程: 订阅确认: {msg}")

            # 监听消息
            log("Redis线程: 开始监听消息...")
            while self.running:
                try:
                    msg = pubsub.get_message(timeout=1)
                    if msg:
                        log(f"Redis线程: 收到消息 type={msg['type']}")
                        if msg['type'] == 'message':
                            data = msg['data'].decode('utf-8')
                            log(f"Redis线程: 准备转发到WebSocket, data={data[:100]}")
                            # 使用保存的主 IOLoop 引用从主线程写消息
                            self.main_loop.add_callback(self._send_to_ws, data)
                except Exception as e:
                    log(f"Redis线程: 处理消息出错: {e}")
                    break

            log("Redis线程: 监听结束")
            pubsub.close()
            redis_client.close()
        except Exception as e:
            log(f"Redis线程: 出错: {e}")

    def _send_to_ws(self, data):
        """从主线程发送消息到 WebSocket"""
        try:
            # 检查连接是否打开 - 兼容不同 Tornado 版本
            if self.ws_connection is None:
                log(f"WebSocket: ws_connection 为空，跳过发送")
                return
            # 直接尝试发送，让 Tornado 内部处理连接状态
            self.write_message(data)
            log(f"WebSocket: 消息已发送, data={data[:100]}")
        except Exception as e:
            log(f"WebSocket: 发送消息出错: {e}")

class Application(tornado.web.Application):
    def __init__(self):
        handlers = [
            (r'/ws', WebSocketHandler),
        ]
        super().__init__(handlers)

if __name__ == '__main__':
    log("=" * 50)
    log("Tornado服务器启动...")
    app = Application()
    app.listen(8889)
    log("监听端口 8889")
    tornado.ioloop.IOLoop.current().start()
