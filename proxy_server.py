#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTTP/HTTPS 代理服务器
支持多并发、请求转发、日志记录
作者：LeftJump
"""

import socket
import threading
import select
import time
import logging
import argparse
from urllib.parse import urlparse
import ssl

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class ProxyServer:
    """
    代理服务器主类
    处理客户端连接和请求转发
    """
    
    def __init__(self, host='0.0.0.0', port=8888, max_connections=100):
        """
        初始化代理服务器
        
        Args:
            host: 监听地址，0.0.0.0 表示监听所有网络接口
            port: 监听端口
            max_connections: 最大连接数
        """
        self.host = host
        self.port = port
        self.max_connections = max_connections
        self.socket = None
        self.running = False
        self.connection_count = 0
        self.lock = threading.Lock()
        
    def start(self):
        """
        启动代理服务器
        """
        try:
            # 创建 socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(self.max_connections)
            self.running = True
            
            logger.info(f'代理服务器启动成功，监听 {self.host}:{self.port}')
            logger.info(f'最大连接数: {self.max_connections}')
            logger.info('等待客户端连接...')
            
            # 主循环：接受连接
            while self.running:
                try:
                    client_socket, client_address = self.socket.accept()
                    self.connection_count += 1
                    
                    logger.info(f'新连接来自 {client_address[0]}:{client_address[1]} (总连接数: {self.connection_count})')
                    
                    # 为每个连接创建新线程
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address),
                        daemon=True
                    )
                    client_thread.start()
                    
                except Exception as e:
                    if self.running:
                        logger.error(f'接受连接时出错: {e}')
                        
        except Exception as e:
            logger.error(f'启动服务器失败: {e}')
            raise
        finally:
            self.stop()
    
    def handle_client(self, client_socket, client_address):
        """
        处理客户端请求
        
        Args:
            client_socket: 客户端 socket
            client_address: 客户端地址
        """
        try:
            # 接收客户端请求数据
            request_data = client_socket.recv(4096)
            if not request_data:
                return
            
            # 解析请求
            request_str = request_data.decode('utf-8', errors='ignore')
            request_lines = request_str.split('\r\n')
            
            if not request_lines:
                return
            
            # 解析请求行
            first_line = request_lines[0]
            parts = first_line.split(' ')
            
            if len(parts) < 3:
                return
            
            method = parts[0]
            url = parts[1]
            http_version = parts[2]
            
            logger.info(f'[{client_address[0]}] {method} {url}')
            
            # 处理 CONNECT 方法（HTTPS 代理）
            if method == 'CONNECT':
                self.handle_https_proxy(client_socket, url, client_address)
            # 处理其他 HTTP 方法
            else:
                self.handle_http_proxy(client_socket, request_data, url, client_address)
                
        except Exception as e:
            logger.error(f'处理客户端请求时出错 [{client_address[0]}]: {e}')
        finally:
            client_socket.close()
            with self.lock:
                self.connection_count -= 1
            logger.debug(f'连接关闭 [{client_address[0]}]')
    
    def handle_https_proxy(self, client_socket, url, client_address):
        """
        处理 HTTPS 代理请求（CONNECT 方法）
        
        Args:
            client_socket: 客户端 socket
            url: 目标 URL（格式：host:port）
            client_address: 客户端地址
        """
        try:
            # 解析目标地址
            if ':' in url:
                target_host, target_port = url.split(':', 1)
                target_port = int(target_port)
            else:
                target_host = url
                target_port = 443
            
            # 连接目标服务器
            target_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            target_socket.settimeout(10)
            
            try:
                target_socket.connect((target_host, target_port))
                logger.info(f'[{client_address[0]}] HTTPS 连接成功: {target_host}:{target_port}')
                
                # 告诉客户端连接成功
                client_socket.send(b'HTTP/1.1 200 Connection Established\r\n\r\n')
                
                # 双向转发数据
                self.forward_data(client_socket, target_socket, client_address, target_host)
                
            except socket.timeout:
                logger.error(f'[{client_address[0]}] 连接超时: {target_host}:{target_port}')
                client_socket.send(b'HTTP/1.1 504 Gateway Timeout\r\n\r\n')
            except Exception as e:
                logger.error(f'[{client_address[0]}] 连接失败: {target_host}:{target_port} - {e}')
                client_socket.send(b'HTTP/1.1 502 Bad Gateway\r\n\r\n')
            finally:
                target_socket.close()
                
        except Exception as e:
            logger.error(f'处理 HTTPS 代理时出错 [{client_address[0]}]: {e}')
    
    def handle_http_proxy(self, client_socket, request_data, url, client_address):
        """
        处理 HTTP 代理请求
        
        Args:
            client_socket: 客户端 socket
            request_data: 原始请求数据
            url: 请求 URL
            client_address: 客户端地址
        """
        try:
            # 解析 URL
            if url.startswith('http://') or url.startswith('https://'):
                parsed = urlparse(url)
                target_host = parsed.hostname
                target_port = parsed.port or (443 if parsed.scheme == 'https' else 80)
                target_path = parsed.path or '/'
            else:
                # 从 Host 头获取目标地址
                request_str = request_data.decode('utf-8', errors='ignore')
                lines = request_str.split('\r\n')
                host_header = None
                for line in lines:
                    if line.lower().startswith('host:'):
                        host_header = line.split(':', 1)[1].strip()
                        break
                
                if not host_header:
                    client_socket.send(b'HTTP/1.1 400 Bad Request\r\n\r\n')
                    return
                
                if ':' in host_header:
                    target_host, target_port = host_header.split(':', 1)
                    target_port = int(target_port)
                else:
                    target_host = host_header
                    target_port = 80
                target_path = url
            
            # 连接目标服务器
            target_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            target_socket.settimeout(10)
            
            try:
                target_socket.connect((target_host, target_port))
                logger.info(f'[{client_address[0]}] HTTP 连接成功: {target_host}:{target_port}')
                
                # 修改请求，移除代理相关的头部
                modified_request = self.modify_request(request_data, target_host, target_port, target_path)
                
                # 发送请求到目标服务器
                target_socket.send(modified_request)
                
                # 接收响应并转发给客户端
                while True:
                    response_data = target_socket.recv(4096)
                    if not response_data:
                        break
                    client_socket.send(response_data)
                
            except socket.timeout:
                logger.error(f'[{client_address[0]}] 连接超时: {target_host}:{target_port}')
                client_socket.send(b'HTTP/1.1 504 Gateway Timeout\r\n\r\n')
            except Exception as e:
                logger.error(f'[{client_address[0]}] 连接失败: {target_host}:{target_port} - {e}')
                client_socket.send(b'HTTP/1.1 502 Bad Gateway\r\n\r\n')
            finally:
                target_socket.close()
                
        except Exception as e:
            logger.error(f'处理 HTTP 代理时出错 [{client_address[0]}]: {e}')
    
    def modify_request(self, request_data, target_host, target_port, target_path):
        """
        修改 HTTP 请求，移除代理相关头部
        
        Args:
            request_data: 原始请求数据
            target_host: 目标主机
            target_port: 目标端口
            target_path: 目标路径
            
        Returns:
            修改后的请求数据
        """
        try:
            request_str = request_data.decode('utf-8', errors='ignore')
            lines = request_str.split('\r\n')
            
            # 修改请求行
            if lines:
                method = lines[0].split(' ')[0]
                lines[0] = f'{method} {target_path} HTTP/1.1'
            
            # 移除代理相关头部
            filtered_lines = []
            for line in lines:
                line_lower = line.lower()
                if not (line_lower.startswith('proxy-') or 
                       line_lower.startswith('connection:') or
                       line_lower.startswith('keep-alive:')):
                    filtered_lines.append(line)
            
            # 添加新的 Host 头
            filtered_lines.insert(1, f'Host: {target_host}:{target_port}')
            filtered_lines.insert(2, 'Connection: close')
            
            return '\r\n'.join(filtered_lines).encode('utf-8') + b'\r\n\r\n'
            
        except Exception as e:
            logger.error(f'修改请求时出错: {e}')
            return request_data
    
    def forward_data(self, client_socket, target_socket, client_address, target_host):
        """
        双向转发数据（用于 HTTPS 隧道）
        
        Args:
            client_socket: 客户端 socket
            target_socket: 目标服务器 socket
            client_address: 客户端地址
            target_host: 目标主机
        """
        try:
            sockets = [client_socket, target_socket]
            timeout = 60
            
            while True:
                readable, _, exceptional = select.select(sockets, [], sockets, timeout)
                
                if exceptional:
                    break
                
                if not readable:
                    break
                
                for sock in readable:
                    try:
                        data = sock.recv(4096)
                        if not data:
                            return
                        
                        # 转发数据
                        if sock is client_socket:
                            target_socket.send(data)
                        else:
                            client_socket.send(data)
                            
                    except Exception as e:
                        logger.debug(f'转发数据时出错 [{client_address[0]}]: {e}')
                        return
                        
        except Exception as e:
            logger.debug(f'数据转发结束 [{client_address[0]}]: {e}')
    
    def stop(self):
        """
        停止代理服务器
        """
        self.running = False
        if self.socket:
            try:
                self.socket.close()
                logger.info('代理服务器已停止')
            except:
                pass


def main():
    """
    主函数：解析命令行参数并启动服务器
    """
    parser = argparse.ArgumentParser(description='HTTP/HTTPS 代理服务器')
    parser.add_argument('-H', '--host', default='0.0.0.0', help='监听地址 (默认: 0.0.0.0)')
    parser.add_argument('-p', '--port', type=int, default=8888, help='监听端口 (默认: 8888)')
    parser.add_argument('-m', '--max-connections', type=int, default=100, help='最大连接数 (默认: 100)')
    parser.add_argument('-v', '--verbose', action='store_true', help='详细日志输出')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # 创建并启动服务器
    server = ProxyServer(
        host=args.host,
        port=args.port,
        max_connections=args.max_connections
    )
    
    try:
        server.start()
    except KeyboardInterrupt:
        logger.info('收到中断信号，正在关闭服务器...')
        server.stop()
    except Exception as e:
        logger.error(f'服务器运行出错: {e}')
        server.stop()


if __name__ == '__main__':
    main()

