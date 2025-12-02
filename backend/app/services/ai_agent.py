import json
import logging
import google.generativeai as genai
from app.config.settings import get_settings
from app.database.database import SessionLocal

logger = logging.getLogger(__name__)

class AIAgent:
    """AI Agent that handles customer support with Google Gemini"""
    
    def __init__(self):
        self.settings = get_settings()
        genai.configure(api_key=self.settings.openai_api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")
    
    def chat(self, user_message: str, user_name: str = None, user_email: str = None, conversation_history: list = None) -> dict:
        """
        Process user message through AI agent
        
        Returns:
            {
                "reply": "Bot response",
                "tool_used": "name of tool or None",
                "action_data": {...}
            }
        """
        if conversation_history is None:
            conversation_history = []
        
        system_prompt = """You are a friendly and helpful customer support agent for an e-commerce company.

IMPORTANT: You MUST use tools for these situations:
1. When customer asks about order status → Use get_order_status(order_id: 'ORD-XXX')
2. When customer reports an issue/problem → Use create_ticket(user_name: 'Name', user_email: 'email@example.com', issue: 'description')
3. When issue is complex or customer is angry → Use escalate_to_human(ticket_id: 'TICKET-XXX', reason: 'reason')

Format tool calls like this: [TOOL: get_order_status(order_id: 'ORD-001')]

Your responsibilities:
- Check order status when asked
- Create support tickets for issues
- Escalate to human support when needed
- Be polite, professional, and helpful
- Always ask for clarification if needed"""
        
        try:
            # Build conversation string
            conversation_text = ""
            for msg in conversation_history:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                conversation_text += f"{role}: {content}\n"
            
            # Create the prompt
            full_prompt = f"""{system_prompt}

Previous conversation:
{conversation_text}

Customer: {user_message}

Respond naturally. If you need to use a tool, mention it in your response like:
[TOOL: get_order_status(order_id: 'ORD-123')]
[TOOL: create_ticket(user_name: 'John', user_email: 'john@example.com', issue: 'Order broken')]
[TOOL: escalate_to_human(ticket_id: 'TICKET-1', reason: 'Complex issue')]
"""
            
            # Call Gemini
            response = self.model.generate_content(full_prompt)
            reply = response.text
            
            tool_used = None
            action_data = None
            
            # Check if response contains tool calls
            if "[TOOL:" in reply:
                # Extract tool call from response
                tool_start = reply.find("[TOOL:")
                tool_end = reply.find("]", tool_start)
                
                if tool_start != -1 and tool_end != -1:
                    tool_call_text = reply[tool_start + 6:tool_end]
                    
                    # Parse and execute tool
                    if "get_order_status" in tool_call_text:
                        tool_used = "get_order_status"
                        order_id = tool_call_text.split("'")[1]
                        action_data = self._get_order_status(order_id)
                        logger.info(f"Tool called: {tool_used} with order_id: {order_id}")
                        
                        # Add tool result to reply
                        if action_data["status"] == "success":
                            order_data = action_data["data"]
                            reply = f"Your order {order_id} is currently **{order_data['status']}**. Estimated delivery: {order_data['estimated_delivery']}. Description: {order_data['description']}"
                        else:
                            reply = f"I couldn't find order {order_id}. Please check the order number and try again."
                    
                    elif "create_ticket" in tool_call_text:
                        tool_used = "create_ticket"
                        parts = tool_call_text.split("'")
                        user_name_param = parts[1] if len(parts) > 1 else user_name or "Unknown"
                        user_email_param = parts[3] if len(parts) > 3 else user_email or "unknown@example.com"
                        issue = parts[5] if len(parts) > 5 else user_message
                        action_data = self._create_ticket(user_name_param, user_email_param, issue)
                        logger.info(f"Tool called: {tool_used}")
                        
                        # Add ticket result to reply
                        if action_data["status"] == "success":
                            ticket_id = action_data["data"]["ticket_id"]
                            reply = f"I've created a support ticket for you! Your ticket ID is: **{ticket_id}**. Our support team will get back to you soon."
                        else:
                            reply = "I encountered an error creating the ticket. Please try again."
                    
                    elif "escalate_to_human" in tool_call_text:
                        tool_used = "escalate_to_human"
                        parts = tool_call_text.split("'")
                        ticket_id = parts[1] if len(parts) > 1 else "TICKET-000"
                        reason = parts[3] if len(parts) > 3 else "Complex issue"
                        action_data = self._escalate_to_human(ticket_id, reason)
                        logger.info(f"Tool called: {tool_used}")
                        
                        # Add escalation result to reply
                        if action_data["status"] == "success":
                            reply = f"I've escalated your issue (Ticket: {ticket_id}) to our human support team. They will contact you shortly!"
                        else:
                            reply = "I encountered an error escalating your issue. Please try again."
                    
                    # Remove tool call from reply for cleaner output
                    reply = reply.replace(f"[TOOL:{tool_call_text}]", "").strip()
            
            return {
                "reply": reply,
                "tool_used": tool_used,
                "action_data": action_data
            }
        
        except Exception as e:
            logger.error(f"Error in AI agent: {str(e)}")
            return {
                "reply": "Sorry, I encountered an error. Please try again.",
                "tool_used": None,
                "action_data": None
            }
    
    def _get_order_status(self, order_id: str) -> dict:
        """Get order status from database"""
        try:
            from app.services.database_service import DatabaseService
            db = SessionLocal()
            result = DatabaseService.get_order_by_id(db, order_id)
            db.close()
            return result
        except Exception as e:
            logger.error(f"Error getting order status: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def _create_ticket(self, user_name: str, user_email: str, issue: str) -> dict:
        """Create a support ticket in database"""
        try:
            from app.services.database_service import DatabaseService
            db = SessionLocal()
            result = DatabaseService.create_ticket(db, user_name, user_email, issue)
            db.close()
            return result
        except Exception as e:
            logger.error(f"Error creating ticket: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def _escalate_to_human(self, ticket_id: str, reason: str) -> dict:
        """Escalate ticket to human support"""
        try:
            from app.services.database_service import DatabaseService
            db = SessionLocal()
            result = DatabaseService.escalate_ticket(db, ticket_id, reason)
            db.close()
            return result
        except Exception as e:
            logger.error(f"Error escalating ticket: {str(e)}")
            return {"status": "error", "message": str(e)}


# Create a singleton instance
ai_agent = AIAgent()