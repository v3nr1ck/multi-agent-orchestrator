"""
Slack webhook integration for receiving user requests and sending status updates.

This module handles incoming Slack webhook events and sends formatted messages
back to Slack channels.
"""

import logging
import hmac
import hashlib
import time
from typing import Dict, Any, Optional
from datetime import datetime

import aiohttp
from fastapi import Request, HTTPException

logger = logging.getLogger(__name__)


class SlackWebhookHandler:
    """Handler for Slack webhook integration."""
    
    def __init__(self, signing_secret: str, bot_token: Optional[str] = None):
        """
        Initialize Slack webhook handler.
        
        Args:
            signing_secret: Slack signing secret for verifying requests
            bot_token: Slack bot token for sending messages (optional)
        """
        self.signing_secret = signing_secret
        self.bot_token = bot_token
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def verify_signature(self, request: Request) -> bool:
        """
        Verify Slack request signature.
        
        Args:
            request: FastAPI request object
            
        Returns:
            True if signature is valid
        """
        try:
            # Get headers
            timestamp = request.headers.get('X-Slack-Request-Timestamp')
            signature = request.headers.get('X-Slack-Signature')
            
            if not timestamp or not signature:
                logger.warning("Missing Slack signature headers")
                return False
                
            # Prevent replay attacks
            current_time = int(time.time())
            if abs(current_time - int(timestamp)) > 60 * 5:  # 5 minutes
                logger.warning("Slack request timestamp too old")
                return False
                
            # Read request body
            body = await request.body()
            body_text = body.decode('utf-8')
            
            # Create basestring
            basestring = f"v0:{timestamp}:{body_text}"
            
            # Calculate signature
            my_signature = 'v0=' + hmac.new(
                self.signing_secret.encode('utf-8'),
                basestring.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            # Compare signatures
            return hmac.compare_digest(my_signature, signature)
            
        except Exception as e:
            logger.error(f"Error verifying Slack signature: {e}")
            return False
            
    async def handle_event(self, request: Request) -> Dict[str, Any]:
        """
        Handle incoming Slack event.
        
        Args:
            request: FastAPI request object
            
        Returns:
            Response dictionary
        """
        # Verify signature
        if not await self.verify_signature(request):
            raise HTTPException(status_code=401, detail="Invalid Slack signature")
            
        # Parse event
        event_data = await request.json()
        
        # Handle URL verification challenge
        if event_data.get("type") == "url_verification":
            return {"challenge": event_data.get("challenge")}
            
        # Handle event callback
        if event_data.get("type") == "event_callback":
            event = event_data.get("event", {})
            
            # Handle message events
            if event.get("type") == "message" and not event.get("subtype"):
                return await self._handle_message_event(event, event_data)
                
            # Handle app mentions
            elif event.get("type") == "app_mention":
                return await self._handle_app_mention(event, event_data)
                
        return {"status": "ok", "message": "Event received"}
        
    async def _handle_message_event(self, event: Dict[str, Any], 
                                   event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a regular message event."""
        user_message = event.get("text", "")
        channel = event.get("channel")
        user = event.get("user")
        
        logger.info(f"Slack message from user {user} in channel {channel}: {user_message[:50]}...")
        
        # Here we would forward to the orchestrator
        # For now, just acknowledge
        return {
            "status": "received",
            "channel": channel,
            "user": user,
            "message": user_message,
            "processed": False,
            "note": "Message would be forwarded to orchestrator"
        }
        
    async def _handle_app_mention(self, event: Dict[str, Any],
                                 event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an app mention event."""
        text = event.get("text", "")
        channel = event.get("channel")
        user = event.get("user")
        
        logger.info(f"Slack app mention from user {user}: {text[:50]}...")
        
        # Send immediate acknowledgment
        if self.bot_token:
            await self.send_message(
                channel=channel,
                text=f"Hi <@{user}>! I've received your request: '{text}'. Processing now...",
                thread_ts=event.get("ts")
            )
            
        return {
            "status": "mention_received",
            "channel": channel,
            "user": user,
            "text": text
        }
        
    async def send_message(self, channel: str, text: str, 
                          blocks: Optional[list] = None,
                          thread_ts: Optional[str] = None) -> bool:
        """
        Send a message to a Slack channel.
        
        Args:
            channel: Slack channel ID
            text: Message text
            blocks: Slack blocks for rich formatting (optional)
            thread_ts: Thread timestamp for replying in thread (optional)
            
        Returns:
            True if successful
        """
        if not self.bot_token:
            logger.warning("No bot token configured, cannot send message")
            return False
            
        if not self.session:
            self.session = aiohttp.ClientSession()
            
        try:
            url = "https://slack.com/api/chat.postMessage"
            headers = {
                "Authorization": f"Bearer {self.bot_token}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "channel": channel,
                "text": text
            }
            
            if blocks:
                payload["blocks"] = blocks
                
            if thread_ts:
                payload["thread_ts"] = thread_ts
                
            async with self.session.post(url, headers=headers, json=payload) as response:
                result = await response.json()
                
                if result.get("ok"):
                    logger.info(f"Message sent to Slack channel {channel}")
                    return True
                else:
                    logger.error(f"Failed to send Slack message: {result.get('error')}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error sending Slack message: {e}")
            return False
            
    async def send_status_update(self, task_id: str, status: str, 
                                details: Dict[str, Any]) -> bool:
        """
        Send a status update to Slack.
        
        Args:
            task_id: Task ID
            status: Current status
            details: Additional details
            
        Returns:
            True if successful
        """
        # Get channel from task context (in production)
        channel = details.get("slack_channel", "general")
        
        # Create formatted message
        text = f"Task Update: {task_id}\nStatus: {status}"
        
        # Create blocks for rich formatting
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"Task Update: {task_id}"
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Status:*\n{status}"
                    },
                    {
                        "type": "mrkdwn", 
                        "text": f"*Time:*\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    }
                ]
            }
        ]
        
        # Add details if provided
        if details.get("progress"):
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Progress:* {details.get('progress')}"
                }
            })
            
        if details.get("next_step"):
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Next Step:* {details.get('next_step')}"
                }
            })
            
        # Add actions if needed
        if details.get("requires_approval"):
            blocks.append({
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Approve"
                        },
                        "style": "primary",
                        "value": f"approve_{task_id}"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Reject"
                        },
                        "style": "danger",
                        "value": f"reject_{task_id}"
                    }
                ]
            })
            
        return await self.send_message(channel, text, blocks)
        
    async def close(self):
        """Close the HTTP session."""
        if self.session:
            await self.session.close()
            self.session = None