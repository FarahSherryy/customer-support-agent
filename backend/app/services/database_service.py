from sqlalchemy.orm import Session
from app.models.models import User, Order, Ticket
from app.schemas.schemas import UserCreate, OrderCreate, TicketCreate
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service to handle all database operations"""

    @staticmethod
    def get_or_create_user(db: Session, user_name: str, user_email: str) -> User:
        """Get existing user or create new one"""
        user = db.query(User).filter(User.email == user_email).first()

        if not user:
            user = User(name=user_name, email=user_email)
            db.add(user)
            db.commit()
            db.refresh(user)
            logger.info(f"Created new user: {user_email}")

        return user

    @staticmethod
    def get_order_by_id(db: Session, order_id: str) -> dict:
        """Get order status from database"""
        order = db.query(Order).filter(Order.order_id == order_id).first()

        if not order:
            return {"status": "not_found", "message": f"Order {order_id} not found"}

        return {
            "status": "success",
            "order_id": order.order_id,
            "data": {
                "status": order.status,
                "estimated_delivery": (
                    str(order.estimated_delivery)
                    if order.estimated_delivery
                    else "Unknown"
                ),
                "description": order.description or "No description",
            },
        }

    @staticmethod
    def create_ticket(db: Session, user_name: str, user_email: str, issue: str) -> dict:
        """Create a support ticket in database"""
        try:
            # Get or create user
            user = DatabaseService.get_or_create_user(db, user_name, user_email)

            # Create ticket
            ticket_id = f"TICKET-{user.id}-{db.query(Ticket).count() + 1}"
            ticket = Ticket(
                ticket_id=ticket_id, user_id=user.id, issue=issue, status="open"
            )

            db.add(ticket)
            db.commit()
            db.refresh(ticket)

            logger.info(f"Created ticket: {ticket_id}")

            return {
                "status": "success",
                "ticket_id": ticket_id,
                "message": "Ticket created successfully",
                "data": {
                    "ticket_id": ticket_id,
                    "user_name": user_name,
                    "user_email": user_email,
                    "issue": issue,
                    "status": ticket.status,
                },
            }
        except Exception as e:
            logger.error(f"Error creating ticket: {str(e)}")
            return {"status": "error", "message": str(e)}

    @staticmethod
    def escalate_ticket(db: Session, ticket_id: str, reason: str) -> dict:
        """Escalate ticket to human support"""
        try:
            ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()

            if not ticket:
                return {
                    "status": "not_found",
                    "message": f"Ticket {ticket_id} not found",
                }

            ticket.is_escalated = True
            ticket.status = "escalated"
            db.commit()

            logger.info(f"Escalated ticket: {ticket_id}")

            return {
                "status": "success",
                "ticket_id": ticket_id,
                "message": "Ticket escalated to human support team",
                "data": {
                    "ticket_id": ticket_id,
                    "escalated": True,
                    "reason": reason,
                    "status": ticket.status,
                },
            }
        except Exception as e:
            logger.error(f"Error escalating ticket: {str(e)}")
            return {"status": "error", "message": str(e)}

    @staticmethod
    def seed_sample_data(db: Session):
        """Create sample data for testing"""
        from datetime import datetime, timedelta

        # If any orders exist, assume data was already seeded
        if db.query(Order).count() > 0:
            logger.info("Seed skipped: orders already exist.")
            return

        # Ensure the sample user exists (idempotent)
        user = DatabaseService.get_or_create_user(db, "John Doe", "john@example.com")

        # Create sample orders with proper datetime objects
        orders = [
            Order(
                order_id="ORD-001",
                user_id=user.id,
                status="shipped",
                description="Laptop Computer",
                estimated_delivery=datetime(2025, 1, 20),
            ),
            Order(
                order_id="ORD-002",
                user_id=user.id,
                status="delivered",
                description="Wireless Mouse",
                estimated_delivery=datetime(2025, 1, 15),
            ),
            Order(
                order_id="ORD-003",
                user_id=user.id,
                status="processing",
                description="USB-C Cable",
                estimated_delivery=datetime(2025, 1, 25),
            ),
        ]

        # Insert orders only if their IDs don't exist (idempotent)
        for order in orders:
            exists = db.query(Order).filter(Order.order_id == order.order_id).first()
            if not exists:
                db.add(order)

        db.commit()
        logger.info("Sample data seeded successfully!")
