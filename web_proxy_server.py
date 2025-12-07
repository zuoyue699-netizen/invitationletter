#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web服务器 + 代理服务器
既能托管静态网站（邀请函），又能作为HTTP/HTTPS代理
作者：LeftJump
"""

import os
import socket
import threading
import logging
import argparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
import mimetypes

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class WebProxyHandler(BaseHTTPRequestHandler):
    """
    处理HTTP请求的处理器
    既能返回静态文件，又能转发代理请求
    """
    
    # 静态文件目录（当前目录）
    static_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 需要直接返回的静态文件扩展名
    static_extensions = {
        '.html', '.css', '.js', '.jpg', '.jpeg', '.png', '.gif', 
        '.svg', '.ico', '.mp3', '.mp4', '.woff', '.woff2', '.ttf',
        '.json', '.xml', '.txt'
    }
    
    def log_message(self, format, *args):
        """
        自定义日志格式
        """
        logger.info(f'[{self.client_address[0]}] {format % args}')
    
    def do_HEAD(self):
        """
        处理HEAD请求（只返回头部，不返回内容）
        """
        try:
            parsed_path = urlparse(self.path)
            path = unquote(parsed_path.path)  # URL解码
            
            # 如果是根路径，返回 index.html 的头部
            if path == '/' or path == '/index.html':
                self.serve_file('index.html', head_only=True)
            # 如果是静态文件，返回文件头部
            elif any(path.lower().endswith(ext) for ext in self.static_extensions):
                filename = os.path.basename(path)
                self.serve_file(filename, head_only=True)
            else:
                self.send_error(404, 'Not Found')
                
        except Exception as e:
            logger.error(f'处理HEAD请求时出错: {e}')
            self.send_error(500, f'服务器内部错误: {str(e)}')
    
    def do_GET(self):
        """
        处理GET请求
        """
        try:
            parsed_path = urlparse(self.path)
            path = unquote(parsed_path.path)  # URL解码，处理中文文件名
            
            # 如果是根路径，返回 index.html
            if path == '/' or path == '/index.html':
                self.serve_file('index.html')
            # 如果是静态文件，直接返回
            elif any(path.lower().endswith(ext) for ext in self.static_extensions):
                filename = os.path.basename(path)
                self.serve_file(filename)
            # 如果是代理请求（通过查询参数）
            elif parsed_path.query and 'proxy_url' in parse_qs(parsed_path.query):
                self.handle_proxy_request(parsed_path)
            # 其他情况，返回 index.html（SPA路由）
            else:
                self.serve_file('index.html')
                
        except Exception as e:
            logger.error(f'处理GET请求时出错: {e}')
            self.send_error(500, f'服务器内部错误: {str(e)}')
    
    def do_POST(self):
        """
        处理POST请求（主要用于代理）
        """
        try:
            parsed_path = urlparse(self.path)
            # POST请求通常用于代理转发
            if parsed_path.query and 'proxy_url' in parse_qs(parsed_path.query):
                self.handle_proxy_request(parsed_path, method='POST')
            else:
                self.send_error(404, 'Not Found')
        except Exception as e:
            logger.error(f'处理POST请求时出错: {e}')
            self.send_error(500, f'服务器内部错误: {str(e)}')
    
    def do_CONNECT(self):
        """
        处理HTTPS代理请求（CONNECT方法）
        """
        try:
            # 解析目标地址
            host_port = self.path.split(':')
            if len(host_port) != 2:
                self.send_error(400, 'Bad Request')
                return
            
            target_host = host_port[0]
            target_port = int(host_port[1])
            
            logger.info(f'HTTPS代理连接: {target_host}:{target_port}')
            
            # 连接目标服务器
            try:
                target_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                target_socket.settimeout(10)
                target_socket.connect((target_host, target_port))
                
                # 告诉客户端连接成功
                self.wfile.write(b'HTTP/1.1 200 Connection Established\r\n\r\n')
                
                # 双向转发数据
                self.forward_https_tunnel(self.connection, target_socket)
                
            except Exception as e:
                logger.error(f'HTTPS代理连接失败: {e}')
                self.send_error(502, 'Bad Gateway')
            finally:
                try:
                    target_socket.close()
                except:
                    pass
                    
        except Exception as e:
            logger.error(f'处理CONNECT请求时出错: {e}')
            self.send_error(500, 'Internal Server Error')
    
    def find_file_case_insensitive(self, filename):
        """
        不区分大小写查找文件
        
        Args:
            filename: 文件名
            
        Returns:
            找到的文件路径，如果没找到返回None
        """
        # 先尝试精确匹配
        filepath = os.path.join(self.static_dir, filename)
        if os.path.exists(filepath):
            return filepath
        
        # 如果不区分大小写查找
        filename_lower = filename.lower()
        for item in os.listdir(self.static_dir):
            if item.lower() == filename_lower:
                return os.path.join(self.static_dir, item)
        
        return None
    
    def serve_file(self, filename, head_only=False):
        """
        返回静态文件
        
        Args:
            filename: 文件名
            head_only: 是否只返回头部（HEAD请求）
        """
        try:
            # 不区分大小写查找文件
            filepath = self.find_file_case_insensitive(filename)
            
            if not filepath:
                logger.warning(f'文件不存在: {filename}')
                self.send_error(404, 'File Not Found')
                return
            
            # 安全检查：防止路径遍历攻击
            if not os.path.abspath(filepath).startswith(os.path.abspath(self.static_dir)):
                self.send_error(403, 'Forbidden')
                return
            
            # 读取文件
            with open(filepath, 'rb') as f:
                content = f.read()
            
            # 获取MIME类型
            mime_type, _ = mimetypes.guess_type(filepath)
            if not mime_type:
                mime_type = 'application/octet-stream'
            
            # 发送响应
            self.send_response(200)
            self.send_header('Content-Type', mime_type)
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'public, max-age=3600')
            self.send_header('Access-Control-Allow-Origin', '*')  # 允许跨域
            self.end_headers()
            
            # HEAD请求不发送内容
            if not head_only:
                self.wfile.write(content)
            
            logger.debug(f'返回文件: {os.path.basename(filepath)} ({len(content)} bytes)')
            
        except Exception as e:
            logger.error(f'返回文件时出错: {e}')
            self.send_error(500, 'Internal Server Error')
    
    def handle_proxy_request(self, parsed_path, method='GET'):
        """
        处理代理请求
        
        Args:
            parsed_path: 解析后的路径
            method: HTTP方法
        """
        try:
            query_params = parse_qs(parsed_path.query)
            proxy_url = query_params.get('proxy_url', [None])[0]
            
            if not proxy_url:
                self.send_error(400, 'Missing proxy_url parameter')
                return
            
            # 解析目标URL
            target_parsed = urlparse(proxy_url)
            target_host = target_parsed.hostname
            target_port = target_parsed.port or (443 if target_parsed.scheme == 'https' else 80)
            target_path = target_parsed.path or '/'
            
            logger.info(f'代理请求: {method} {proxy_url}')
            
            # 创建到目标服务器的连接
            target_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            target_socket.settimeout(10)
            
            try:
                target_socket.connect((target_host, target_port))
                
                # 构建请求
                request_line = f'{method} {target_path} HTTP/1.1\r\n'
                headers = f'Host: {target_host}\r\n'
                headers += 'Connection: close\r\n'
                
                # 如果是POST，读取请求体
                if method == 'POST':
                    content_length = int(self.headers.get('Content-Length', 0))
                    if content_length > 0:
                        body = self.rfile.read(content_length)
                        headers += f'Content-Length: {content_length}\r\n'
                    else:
                        body = b''
                else:
                    body = b''
                
                # 发送请求
                request = (request_line + headers + '\r\n').encode('utf-8') + body
                target_socket.send(request)
                
                # 接收响应
                response = b''
                while True:
                    data = target_socket.recv(4096)
                    if not data:
                        break
                    response += data
                
                # 转发响应给客户端
                self.wfile.write(response)
                
            except Exception as e:
                logger.error(f'代理请求失败: {e}')
                self.send_error(502, 'Bad Gateway')
            finally:
                target_socket.close()
                
        except Exception as e:
            logger.error(f'处理代理请求时出错: {e}')
            self.send_error(500, 'Internal Server Error')
    
    def forward_https_tunnel(self, client_conn, target_socket):
        """
        转发HTTPS隧道数据
        
        Args:
            client_conn: 客户端连接
            target_socket: 目标服务器socket
        """
        import select
        
        try:
            client_socket = client_conn.makefile('rwb', 0)
            
            while True:
                readable, _, exceptional = select.select(
                    [client_conn, target_socket], 
                    [], 
                    [client_conn, target_socket], 
                    60
                )
                
                if exceptional:
                    break
                
                if not readable:
                    continue
                
                for sock in readable:
                    try:
                        data = sock.recv(4096)
                        if not data:
                            return
                        
                        if sock is client_conn:
                            target_socket.send(data)
                        else:
                            client_conn.send(data)
                    except:
                        return
        except Exception as e:
            logger.debug(f'HTTPS隧道转发结束: {e}')


class WebProxyServer:
    """
    Web服务器 + 代理服务器
    """
    
    def __init__(self, host='0.0.0.0', port=8888):
        """
        初始化服务器
        
        Args:
            host: 监听地址
            port: 监听端口
        """
        self.host = host
        self.port = port
        self.server = None
    
    def start(self):
        """
        启动服务器
        """
        try:
            self.server = HTTPServer((self.host, self.port), WebProxyHandler)
            logger.info(f'服务器启动成功')
            logger.info(f'监听地址: {self.host}:{self.port}')
            logger.info(f'访问邀请函: http://{self.host if self.host != "0.0.0.0" else "你的服务器IP"}:{self.port}')
            logger.info(f'静态文件目录: {WebProxyHandler.static_dir}')
            logger.info('等待请求...')
            
            self.server.serve_forever()
            
        except KeyboardInterrupt:
            logger.info('收到中断信号，正在关闭服务器...')
            self.stop()
        except Exception as e:
            logger.error(f'服务器运行出错: {e}')
            raise
        finally:
            self.stop()
    
    def stop(self):
        """
        停止服务器
        """
        if self.server:
            self.server.shutdown()
            logger.info('服务器已停止')


def main():
    """
    主函数
    """
    parser = argparse.ArgumentParser(description='Web服务器 + 代理服务器')
    parser.add_argument('-H', '--host', default='0.0.0.0', help='监听地址 (默认: 0.0.0.0)')
    parser.add_argument('-p', '--port', type=int, default=8888, help='监听端口 (默认: 8888)')
    parser.add_argument('-v', '--verbose', action='store_true', help='详细日志输出')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # 检查必要文件是否存在
    index_path = os.path.join(os.path.dirname(__file__), 'index.html')
    if not os.path.exists(index_path):
        logger.warning(f'警告: 未找到 index.html 文件 ({index_path})')
        logger.warning('请确保 index.html 和服务器程序在同一目录')
    
    # 创建并启动服务器
    server = WebProxyServer(host=args.host, port=args.port)
    
    try:
        server.start()
    except Exception as e:
        logger.error(f'启动失败: {e}')
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())

