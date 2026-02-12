#!/usr/bin/env python3
"""
Flask API 服务端
接收企业微信消息推送
"""

import json
import xml.etree.ElementTree as ET
from flask import Flask, request, make_response
from typing import Dict, Any
from loguru import logger


# 微信消息加解密库（需要安装 wechatpy）
try:
    from wechatpy.crypto import WeChatCrypto
    from wechatpy.exceptions import InvalidSignatureException
    WECHATPY_AVAILABLE = True
except ImportError:
    WECHATPY_AVAILABLE = False
    logger.warning("⚠️ wechatpy 未安装，消息加解密功能不可用")


def create_app(wecom_bot, config: Dict[str, Any]) -> Flask:
    """
    创建 Flask 应用
    
    Args:
        wecom_bot: 企业微信机器人实例
        config: 配置字典
        
    Returns:
        Flask 应用实例
    """
    app = Flask(__name__)
    
    # 企业微信配置
    token = config["wecom"].get("token", "")
    encoding_aes_key = config["wecom"].get("encoding_aes_key", "")
    corp_id = config["wecom"].get("corp_id", "")
    
    if WECHATPY_AVAILABLE and encoding_aes_key:
        crypto = WeChatCrypto(token, encoding_aes_key, corp_id)
    else:
        crypto = None
    
    @app.route("/wecom/callback", methods=["GET", "POST"])
    def wecom_callback():
        """
        企业微信回调接口
        """
        if request.method == "GET":
            # 验证URL
            signature = request.args.get("msg_signature", "")
            timestamp = request.args.get("timestamp", "")
            nonce = request.args.get("nonce", "")
            echostr = request.args.get("echostr", "")
            
            if crypto:
                try:
                    echo = crypto.check_signature(signature, timestamp, nonce, echostr)
                    return make_response(echo)
                except InvalidSignatureException:
                    logger.error("❌ 签名验证失败")
                    return "Invalid signature", 403
            else:
                return make_response(echostr)
        
        else:  # POST
            # 处理消息
            signature = request.args.get("msg_signature", "")
            timestamp = request.args.get("timestamp", "")
            nonce = request.args.get("nonce", "")
            
            try:
                # 解密消息
                if crypto:
                    msg_xml = crypto.decrypt_message(
                        request.data,
                        signature,
                        timestamp,
                        nonce
                    )
                else:
                    msg_xml = request.data
                
                # 解析XML
                msg_dict = parse_message(msg_xml)
                logger.info(f"📨 收到消息: {msg_dict}")
                
                # 处理消息
                reply_content = wecom_bot.handle_message(msg_dict)
                
                # 构造回复
                reply_xml = build_reply(msg_dict, reply_content)
                
                # 加密回复
                if crypto:
                    reply_xml = crypto.encrypt_message(
                        reply_xml,
                        nonce,
                        timestamp
                    )
                
                response = make_response(reply_xml)
                response.content_type = "application/xml"
                return response
            
            except Exception as e:
                logger.error(f"❌ 处理消息失败: {e}")
                return "Error", 500
    
    @app.route("/health", methods=["GET"])
    def health_check():
        """健康检查"""
        return {"status": "ok", "timestamp": datetime.now().isoformat()}
    
    @app.route("/api/workflows", methods=["GET"])
    def list_workflows():
        """获取工作流列表"""
        user_id = request.args.get("user_id", "")
        workflows = wecom_bot.workflow_engine.list_user_workflows(user_id)
        return {"workflows": workflows}
    
    return app


def parse_message(xml_data: bytes) -> Dict[str, str]:
    """
    解析微信消息XML
    
    Args:
        xml_data: XML数据
        
    Returns:
        消息字典
    """
    root = ET.fromstring(xml_data)
    msg_dict = {}
    for child in root:
        msg_dict[child.tag] = child.text
    return msg_dict


def build_reply(msg_dict: Dict[str, str], content: str) -> str:
    """
    构造回复消息XML
    
    Args:
        msg_dict: 收到的消息字典
        content: 回复内容
        
    Returns:
        XML字符串
    """
    from_user = msg_dict.get("FromUserName", "")
    to_user = msg_dict.get("ToUserName", "")
    create_time = msg_dict.get("CreateTime", str(int(datetime.now().timestamp())))
    
    xml_template = f"""<xml>
<ToUserName><![CDATA[{from_user}]]></ToUserName>
<FromUserName><![CDATA[{to_user}]]></FromUserName>
<CreateTime>{create_time}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content}]]></Content>
</xml>"""
    
    return xml_template


from datetime import datetime
