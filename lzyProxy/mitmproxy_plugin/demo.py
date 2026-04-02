import mitmproxy.http
from mitmproxy import ctx

class Counter:
  
    async def request(self, flow: mitmproxy.http.HTTPFlow):
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!")
        ctx.log.info(f"=== 所有请求测试 ===")
        ctx.log.info(f"URL: {flow.request.url}")
        ctx.log.info(f"方法: {flow.request.method}")
        if 'baidu' in flow.request.url:
            ctx.log.info(f"=== 百度请求测试 ===")
            ctx.log.info(f"URL: {flow.request.url}")
            ctx.log.info(f"方法: {flow.request.method}")
            ctx.log.info(f"Headers: {dict(flow.request.headers)}")
            if flow.request.content:
                ctx.log.info(f"Body: {flow.request.content.decode('utf-8', errors='ignore')}")
            ctx.log.info("===================")
        ctx.log.info("===================")
    def response(self, flow: mitmproxy.http.HTTPFlow):
        # 测试代码：打印baidu.com的响应
        ctx.log.info(f"接受到响应！！！")
        if 'baidu.com' in flow.request.url:
            ctx.log.info(f"=== 百度响应测试 ===")
            ctx.log.info(f"URL: {flow.request.url}")
            ctx.log.info(f"状态码: {flow.response.status_code}")
            ctx.log.info(f"Headers: {dict(flow.response.headers)}")
            if flow.response.content:
                ctx.log.info(f"Body: {flow.response.content.decode('utf-8', errors='ignore')[:500]}...")  # 只显示前500个字符
            if hasattr(flow, 'request_time_ms'):
                ctx.log.info(f"请求时长: {flow.request_time_ms}ms")
            ctx.log.info("===================")
        
        print(flow.response.status_code)#获取网页状态码
        
addons = [
    Counter()
]
